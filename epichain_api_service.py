#!/usr/bin/env python3
"""
EpiChain API Service - Receives COVID reports from Canvas and sends blockchain transactions.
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
from epichain.geographic_config import GeographicConfig

app = Flask(__name__)

# Global components
reporter = None
config = None
lab_wallet = None

def initialize_epichain():
    """Initialize EpiChain components."""
    global reporter, config, lab_wallet
    
    try:
        # Load configuration (use GeographicConfig for state-level addresses)
        config = GeographicConfig()
        print(f"✅ Loaded geographic config for network: {config.network_name}")
        print(f"📍 Available addresses: {len(config.addresses)} (includes state-level)")
        
        # Load or create lab wallet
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
                print(f"🔗 Faucets: {config.network_config.get('faucets', [])}")
        except Exception as e:
            print(f"⚠️ Could not check balance: {e}")
        
        # Initialize reporter
        reporter = DiseaseReporter(lab_wallet, config)
        print("✅ EpiChain API service initialized successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to initialize EpiChain: {e}")
        return False

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'EpiChain API',
        'network': config.network_name if config else 'unknown',
        'wallet': lab_wallet.address if lab_wallet else 'not_loaded'
    })

@app.route('/api/report', methods=['POST'])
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
        
        # Handle state-specific addresses with fallback first
        actual_disease_type = disease_type
        try:
            # Check if the disease type exists
            config.get_address(disease_type)
        except ValueError:
            # If state-specific address doesn't exist, fall back to global address
            if '_' in disease_type:
                # Extract base disease type (e.g., 'nh_covid_positive' -> 'covid_positive')
                base_disease = '_'.join(disease_type.split('_')[1:])
                if base_disease in config.addresses:
                    print(f"⚠️ State address {disease_type} not found, using global {base_disease}")
                    actual_disease_type = base_disease
                else:
                    raise ValueError(f"Unknown disease type: {disease_type}. Available: {list(config.addresses.keys())}")
            else:
                raise
        
        # Estimate transaction cost using the actual disease type
        try:
            cost_info = reporter.estimate_gas_cost(actual_disease_type, hex_data)
            print(f"💸 Estimated cost: {cost_info['cost_eth']:.6f} {config.currency}")
        except Exception as e:
            print(f"⚠️ Could not estimate cost: {e}")
        
        # Send blockchain transaction
        tx_hash = reporter.send_report(
            disease_type=actual_disease_type,
            value_eth=0.0001,  # Small amount to represent the report
            data=hex_data
        )
        
        # Prepare response
        response = {
            'success': True,
            'transaction_hash': tx_hash,
            'disease_type': actual_disease_type,
            'original_disease_type': disease_type if actual_disease_type != disease_type else None,
            'explorer_url': f"{config.explorer_url}/tx/{tx_hash}",
            'timestamp': datetime.now().isoformat(),
            'network': config.network_name,
            'cdc_address': config.get_address(actual_disease_type)
        }
        
        print(f"✅ Transaction sent: {tx_hash}")
        print(f"🔗 Explorer: {response['explorer_url']}")
        
        return jsonify(response), 200
        
    except ValueError as e:
        error_msg = str(e)
        if "Insufficient funds" in error_msg:
            print(f"💰 Insufficient funds error: {error_msg}")
            return jsonify({
                'error': 'Insufficient wallet balance for transaction',
                'details': error_msg,
                'suggestion': 'Add more funds to the wallet or wait for lower gas prices'
            }), 402  # Payment Required
        else:
            print(f"❌ Validation error: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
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

def main():
    """Start the EpiChain API service."""
    print("🚀 Starting EpiChain API Service")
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
    
    print(f"\n📡 Canvas Protocol Configuration:")
    print(f"   Update EPICHAIN_API_URL to: http://localhost:8000/api/report")
    
    print("\n" + "=" * 50)
    print("🎯 Service ready! Waiting for COVID reports from Canvas...")
    
    # Start Flask app
    app.run(host='0.0.0.0', port=8000, debug=False)

if __name__ == '__main__':
    main()
