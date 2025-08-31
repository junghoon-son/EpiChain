#!/usr/bin/env python3
"""
EpiChain API Service - Production Version
Receives COVID reports from Canvas and sends blockchain transactions.
"""

import sys
import os
from datetime import datetime
from typing import Dict, Any

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify
from epichain.reporter import DiseaseReporter
from epichain.wallet import LabWallet
from epichain.config import CDCConfig

# Production configuration
PORT = int(os.environ.get('PORT', 8000))
DEBUG = os.environ.get('DEBUG', 'false').lower() == 'true'
API_KEY = os.environ.get('API_KEY')  # Optional API key for security

app = Flask(__name__)

# Global components
reporter = None
config = None
lab_wallet = None

def initialize_epichain():
    """Initialize EpiChain components."""
    global reporter, config, lab_wallet
    
    try:
        # Load configuration
        config = CDCConfig()
        print(f"✅ Loaded CDC config for network: {config.network_name}")
        
        # Load lab wallet from environment or create new one
        private_key = os.getenv('LAB_PRIVATE_KEY')
        if private_key:
            lab_wallet = LabWallet.from_private_key(
                private_key, 
                rpc_url=config.rpc_url,
                rpc_fallbacks=config.network_config.get("rpc_fallbacks", [])
            )
            print(f"✅ Loaded lab wallet: {lab_wallet.address}")
        else:
            # Create new wallet for testing
            lab_wallet = LabWallet.create_new_wallet(rpc_url=config.rpc_url)
            print(f"⚠️ Created new lab wallet: {lab_wallet.address}")
            print(f"⚠️ Private key: {lab_wallet.private_key}")
            print("💡 Set LAB_PRIVATE_KEY environment variable for production")
        
        # Check wallet balance
        try:
            balance = lab_wallet.get_balance()
            print(f"💰 Wallet balance: {balance:.6f} {config.currency}")
            
            if balance < 0.01:
                print("⚠️ Low wallet balance! Request test tokens from faucet")
                faucets = config.network_config.get('faucets', [])
                if faucets:
                    print(f"🔗 Faucets: {faucets}")
        except Exception as e:
            print(f"⚠️ Could not check balance: {e}")
        
        # Initialize reporter
        reporter = DiseaseReporter(lab_wallet, config)
        print("✅ EpiChain API service initialized successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to initialize EpiChain: {e}")
        return False

def require_api_key(f):
    """Decorator to require API key if configured."""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if API_KEY:
            provided_key = request.headers.get('X-API-Key')
            if not provided_key or provided_key != API_KEY:
                return jsonify({'error': 'Invalid or missing API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'EpiChain API',
        'version': '1.0.0',
        'network': config.network_name if config else 'unknown',
        'wallet': lab_wallet.address if lab_wallet else 'not_loaded',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/report', methods=['POST'])
@require_api_key
def receive_covid_report():
    """Receive COVID report from Canvas and send blockchain transaction."""
    try:
        # Parse request data
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Validate required fields
        required_fields = ['disease_type', 'loinc_code', 'result_value', 'test_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        disease_type = data['disease_type']
        loinc_code = data['loinc_code']
        result_value = data['result_value']
        test_name = data['test_name']
        lab_id = data.get('lab_id', 'unknown_lab')
        patient_id = data.get('patient_id', 'unknown_patient')
        
        print(f"📡 Received COVID report: {disease_type}")
        print(f"   LOINC: {loinc_code}")
        print(f"   Result: {result_value}")
        print(f"   Test: {test_name}")
        print(f"   Lab: {lab_id}")
        print(f"   Patient: {patient_id}")
        
        if not reporter:
            return jsonify({'error': 'EpiChain reporter not initialized'}), 500
        
        # Create transaction data
        test_data = f"LOINC:{loinc_code}|Result:{result_value}|Test:{test_name}|Lab:{lab_id}|Patient:{patient_id}"
        hex_data = "0x" + test_data.encode('utf-8').hex()
        
        # Send blockchain transaction
        tx_hash = reporter.send_report(
            disease_type=disease_type,
            value_eth=0.0001,  # Small amount to represent the report
            data=hex_data
        )
        
        # Prepare response
        response = {
            'success': True,
            'transaction_hash': tx_hash,
            'disease_type': disease_type,
            'explorer_url': f"{config.explorer_url}/tx/{tx_hash}",
            'timestamp': datetime.now().isoformat(),
            'network': config.network_name,
            'cdc_address': config.get_address(disease_type)
        }
        
        print(f"✅ Transaction sent: {tx_hash}")
        print(f"🔗 Explorer: {response['explorer_url']}")
        
        return jsonify(response), 200
        
    except ValueError as e:
        print(f"❌ Validation error: {e}")
        return jsonify({'error': str(e)}), 400
        
    except Exception as e:
        print(f"❌ Error processing report: {e}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/addresses', methods=['GET'])
def get_cdc_addresses():
    """Get all CDC addresses."""
    if not config:
        return jsonify({'error': 'Configuration not loaded'}), 500
    
    return jsonify({
        'addresses': config.addresses,
        'categories': config.categories,
        'network': config.network_name,
        'explorer': config.explorer_url
    })

@app.route('/api/wallet', methods=['GET'])
def get_wallet_info():
    """Get wallet information."""
    if not lab_wallet:
        return jsonify({'error': 'Wallet not loaded'}), 500
    
    try:
        balance = lab_wallet.get_balance()
        return jsonify({
            'address': lab_wallet.address,
            'balance': balance,
            'currency': config.currency,
            'network': config.network_name
        })
    except Exception as e:
        return jsonify({'error': f'Could not get wallet info: {e}'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

def main():
    """Start the EpiChain API service."""
    print("🚀 Starting EpiChain API Service (Production)")
    print("=" * 50)
    
    # Initialize EpiChain
    if not initialize_epichain():
        print("❌ Failed to initialize EpiChain components")
        sys.exit(1)
    
    print("\n🌐 API Endpoints:")
    print("   GET  /health          - Health check")
    print("   POST /api/report      - Receive COVID reports")
    print("   GET  /api/addresses   - Get CDC addresses")
    print("   GET  /api/wallet      - Get wallet info")
    
    if API_KEY:
        print(f"\n🔐 API Key authentication enabled")
    else:
        print(f"\n⚠️ No API key configured (set API_KEY env var for security)")
    
    print(f"\n📡 Canvas Protocol Configuration:")
    print(f"   EPICHAIN_API_URL = 'https://your-domain.com/api/report'")
    
    print(f"\n🚀 Starting server on port {PORT}")
    print("=" * 50)
    
    # Start Flask app
    app.run(host='0.0.0.0', port=PORT, debug=DEBUG)

if __name__ == '__main__':
    main()
