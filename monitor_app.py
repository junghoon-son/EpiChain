#!/usr/bin/env python3
"""
EpiChain Transaction Monitor - Live dashboard for CDC address monitoring.
"""

import sys
import os
import json
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from web3 import Web3
from web3.middleware import geth_poa_middleware

from epichain.geographic_config import GeographicConfig

class TransactionMonitor:
    """Monitors blockchain transactions for CDC addresses."""
    
    def __init__(self):
        """Initialize the transaction monitor."""
        self.config = GeographicConfig()
        self.web3 = None
        self.monitoring = False
        self.monitor_thread = None
        
        # Historical data storage (4 hours and 30 minutes)
        self.historical_data = defaultdict(lambda: deque(maxlen=4))  # 4 hours of hourly data
        self.minute_data = defaultdict(lambda: deque(maxlen=30))  # 30 minutes of minute data
        self.hourly_counts = defaultdict(int)  # Current hour counts
        self.minute_counts = defaultdict(int)  # Current minute counts
        self.last_hour = datetime.now().hour
        self.last_minute = datetime.now().minute
        
        # Initialize Web3 connection
        self._initialize_web3()
        
        # Load historical data
        self._load_historical_data()
        
        # Load blockchain historical data (4 hours for demo)
        try:
            self._load_blockchain_history()  # Now faster with 4-hour scan
        except Exception as e:
            print(f"⚠️ Blockchain history load failed: {e}")
            print("⚡ Continuing without historical data")
        
    def _initialize_web3(self):
        """Initialize Web3 connection with POA middleware."""
        try:
            # Try primary RPC
            self.web3 = Web3(Web3.HTTPProvider(self.config.rpc_url))
            
            # Add POA middleware for Polygon Amoy
            self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
            
            if self.web3.is_connected():
                print(f"✅ Connected to {self.config.network_name}")
                print(f"🔗 RPC: {self.config.rpc_url}")
                return
            else:
                raise Exception("Connection failed")
                
        except Exception as e:
            print(f"❌ Failed to connect to primary RPC: {e}")
            
            # Try fallback RPCs
            fallbacks = self.config.network_config.get("rpc_fallbacks", [])
            for fallback_url in fallbacks:
                try:
                    print(f"🔄 Trying fallback RPC: {fallback_url}")
                    self.web3 = Web3(Web3.HTTPProvider(fallback_url))
                    self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
                    
                    if self.web3.is_connected():
                        print(f"✅ Connected to fallback RPC")
                        return
                        
                except Exception as fallback_error:
                    print(f"❌ Fallback failed: {fallback_error}")
                    continue
            
            raise Exception("All RPC connections failed")
    
    def _load_historical_data(self):
        """Load historical transaction data from file."""
        try:
            with open('transaction_history.json', 'r') as f:
                data = json.load(f)
                
            # Convert back to deques for hourly data
            for disease_type, hours in data.get('hourly', {}).items():
                self.historical_data[disease_type] = deque(hours, maxlen=24)
            
            # Convert back to deques for minute data
            for disease_type, minutes in data.get('minutes', {}).items():
                self.minute_data[disease_type] = deque(minutes, maxlen=30)
                
            print(f"✅ Loaded historical data for {len(self.historical_data)} disease types")
            
        except FileNotFoundError:
            print("📊 No historical data found, starting fresh")
        except Exception as e:
            print(f"⚠️ Error loading historical data: {e}")
    
    def _save_historical_data(self):
        """Save historical transaction data to file."""
        try:
            # Convert deques to lists for JSON serialization
            data = {
                'hourly': {disease_type: list(hours) for disease_type, hours in self.historical_data.items()},
                'minutes': {disease_type: list(minutes) for disease_type, minutes in self.minute_data.items()}
            }
            
            with open('transaction_history.json', 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Error saving historical data: {e}")
    
    def _load_blockchain_history(self):
        """Load historical transaction data from blockchain."""
        if not self.web3 or not self.web3.is_connected():
            print("⚠️ No Web3 connection - skipping blockchain history load")
            return
        
        print("📊 Loading blockchain transaction history...")
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("Blockchain scan timed out after 30 seconds")
        
        # Set 30 second timeout
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(30)
        
        try:
            # Get current block number
            current_block = self.web3.eth.block_number
            
            # Look back 1 hour (assuming ~2 second block time for Polygon) 
            blocks_per_hour = 1800  # 3600 seconds / 2 seconds per block
            blocks_to_scan = blocks_per_hour * 1  # 1 hour for faster demo
            
            start_block = max(0, current_block - blocks_to_scan)
            
            print(f"   Scanning blocks {start_block} to {current_block}")
            print(f"   Monitoring {len(self.config.addresses)} addresses")
            
            # Create address to disease type mapping
            address_to_disease = {}
            for disease_type, address in self.config.addresses.items():
                address_to_disease[address.lower()] = disease_type
            
            # Scan blocks in chunks to avoid timeout
            chunk_size = 100  # Smaller chunks for faster response
            total_transactions = 0
            total_chunks = (blocks_to_scan + chunk_size - 1) // chunk_size
            print(f"   Processing {total_chunks} chunks of {chunk_size} blocks each")
            
            for i, chunk_start in enumerate(range(start_block, current_block + 1, chunk_size)):
                chunk_end = min(chunk_start + chunk_size - 1, current_block)
                progress = f"[{i+1}/{total_chunks}]"
                print(f"   {progress} Scanning blocks {chunk_start}-{chunk_end}")
                
                try:
                    # Get transactions in this chunk
                    transactions = self._get_transactions_in_range(chunk_start, chunk_end, address_to_disease)
                    
                    # Process transactions
                    for tx in transactions:
                        self._process_historical_transaction(tx)
                        total_transactions += 1
                    
                    print(f"   Processed blocks {chunk_start}-{chunk_end}: {len(transactions)} transactions")
                    
                except Exception as chunk_error:
                    print(f"   ⚠️ Error processing chunk {chunk_start}-{chunk_end}: {chunk_error}")
                    continue
            
            print(f"✅ Blockchain history loaded: {total_transactions} transactions found")
            
            # Save the updated historical data
            self._save_historical_data()
            
        except Exception as e:
            print(f"❌ Error loading blockchain history: {e}")
        finally:
            # Clear the timeout alarm
            signal.alarm(0)
    
    def _get_transactions_in_range(self, start_block: int, end_block: int, address_mapping: dict) -> list:
        """Get transactions to monitored addresses in block range."""
        transactions = []
        
        try:
            # Get blocks and check transactions
            for block_num in range(start_block, end_block + 1):
                try:
                    block = self.web3.eth.get_block(block_num, full_transactions=True)
                    
                    for tx in block.transactions:
                        # Check if transaction is to one of our monitored addresses
                        if tx.to and tx.to.lower() in address_mapping:
                            disease_type = address_mapping[tx.to.lower()]
                            
                            transactions.append({
                                'hash': tx.hash.hex(),
                                'to': tx.to,
                                'disease_type': disease_type,
                                'timestamp': datetime.fromtimestamp(block.timestamp),
                                'block_number': block_num,
                                'value': tx.value,
                                'gas_used': tx.gas if hasattr(tx, 'gas') else 0
                            })
                    
                except Exception as block_error:
                    # Skip individual block errors
                    continue
            
        except Exception as e:
            print(f"   Error scanning blocks {start_block}-{end_block}: {e}")
        
        return transactions
    
    def _process_historical_transaction(self, tx_data: dict):
        """Process a historical transaction and update counters."""
        disease_type = tx_data['disease_type']
        timestamp = tx_data['timestamp']
        
        # Determine which hour and minute this transaction belongs to
        tx_hour = timestamp.hour
        tx_minute = timestamp.minute
        
        # Add to historical data based on how old it is
        hours_ago = (datetime.now() - timestamp).total_seconds() / 3600
        minutes_ago = (datetime.now() - timestamp).total_seconds() / 60
        
        # Add to hourly data if within last 4 hours
        if hours_ago <= 4:
            hour_index = int(3 - hours_ago)  # Most recent hour is index 3
            if hour_index >= 0:
                # Ensure we have enough data points
                while len(self.historical_data[disease_type]) <= hour_index:
                    self.historical_data[disease_type].append(0)
                
                if hour_index < len(self.historical_data[disease_type]):
                    self.historical_data[disease_type][hour_index] += 1
        
        # Add to minute data if within last 30 minutes
        if minutes_ago <= 30:
            minute_index = int(29 - minutes_ago)  # Most recent minute is index 29
            if minute_index >= 0:
                # Ensure we have enough data points
                while len(self.minute_data[disease_type]) <= minute_index:
                    self.minute_data[disease_type].append(0)
                
                if minute_index < len(self.minute_data[disease_type]):
                    self.minute_data[disease_type][minute_index] += 1
    
    def _update_historical_data(self, disease_type: str):
        """Update historical data with new transaction."""
        current_hour = datetime.now().hour
        current_minute = datetime.now().minute
        
        # Check if we've moved to a new hour
        if current_hour != self.last_hour:
            # Save current hour's data and reset counters
            for dt in self.hourly_counts:
                self.historical_data[dt].append(self.hourly_counts[dt])
            
            self.hourly_counts.clear()
            self.last_hour = current_hour
            
            # Save to file
            self._save_historical_data()
        
        # Check if we've moved to a new minute
        if current_minute != self.last_minute:
            # Save current minute's data and reset counters
            for dt in self.minute_counts:
                self.minute_data[dt].append(self.minute_counts[dt])
            
            self.minute_counts.clear()
            self.last_minute = current_minute
        
        # Increment counters for this disease type
        self.hourly_counts[disease_type] += 1
        self.minute_counts[disease_type] += 1
        
        # Update the current hour in historical data
        if len(self.historical_data[disease_type]) == 0:
            self.historical_data[disease_type].append(self.hourly_counts[disease_type])
        else:
            # Update the last (current) hour
            self.historical_data[disease_type][-1] = self.hourly_counts[disease_type]
        
        # Update the current minute in minute data
        if len(self.minute_data[disease_type]) == 0:
            self.minute_data[disease_type].append(self.minute_counts[disease_type])
        else:
            # Update the last (current) minute
            self.minute_data[disease_type][-1] = self.minute_counts[disease_type]
    
    def start_monitoring(self, socketio_instance):
        """Start monitoring transactions."""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.socketio = socketio_instance
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_transactions, daemon=True)
        self.monitor_thread.start()
        
        print("🔄 Transaction monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring transactions."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        print("🛑 Transaction monitoring stopped")
    
    def _monitor_transactions(self):
        """Monitor blockchain for new transactions."""
        if not self.web3 or not self.web3.is_connected():
            print("❌ Web3 not connected, cannot monitor transactions")
            return
        
        print("👀 Monitoring transactions...")
        last_block = self.web3.eth.block_number
        
        while self.monitoring:
            try:
                current_block = self.web3.eth.block_number
                
                # Check new blocks
                if current_block > last_block:
                    for block_num in range(last_block + 1, current_block + 1):
                        self._check_block_transactions(block_num)
                    
                    last_block = current_block
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"❌ Error checking transactions: {e}")
                time.sleep(5)  # Wait longer on error
    
    def _check_block_transactions(self, block_number: int):
        """Check transactions in a specific block."""
        try:
            block = self.web3.eth.get_block(block_number, full_transactions=True)
            
            for tx in block.transactions:
                # Check if transaction is to one of our CDC addresses
                to_address = tx.get('to')
                if to_address and to_address.lower() in [addr.lower() for addr in self.config.addresses.values()]:
                    self._process_transaction(tx, block.timestamp)
                    
        except Exception as e:
            print(f"❌ Error checking block {block_number}: {e}")
    
    def _process_transaction(self, tx, block_timestamp):
        """Process a transaction to a CDC address."""
        try:
            to_address = tx['to'].lower()
            
            # Find which disease type this address corresponds to
            disease_type = None
            for dt, addr in self.config.addresses.items():
                if addr.lower() == to_address:
                    disease_type = dt
                    break
            
            if not disease_type:
                return
            
            # Extract state information from disease_type
            state_info = self._extract_state_info(disease_type)
            
            # Get transaction details
            tx_hash = tx['hash'].hex()
            from_address = tx['from']
            value_wei = tx['value']
            value_eth = self.web3.from_wei(value_wei, 'ether')
            
            # Try to decode transaction data
            data_hex = tx.get('data', '0x')
            decoded_data = self._decode_transaction_data(data_hex)
            
            # Create transaction info
            tx_info = {
                'hash': tx_hash,
                'from': from_address,
                'to': tx['to'],
                'value_eth': float(value_eth),
                'disease_type': disease_type,
                'state_info': state_info,
                'timestamp': datetime.fromtimestamp(block_timestamp).isoformat(),
                'explorer_url': f"{self.config.explorer_url}/tx/{tx_hash}",
                'decoded_data': decoded_data,
                'category': self._get_category_for_disease(disease_type)
            }
            
            print(f"🔗 New transaction: {disease_type} - {tx_hash[:10]}...")
            
            # Update historical data
            self._update_historical_data(disease_type)
            
            # Emit to connected clients
            if hasattr(self, 'socketio'):
                client_count = len(self.socketio.server.manager.rooms.get('/', {}).get('/', set()))
                print(f"📡 Emitting to {client_count} connected clients")
                
                self.socketio.emit('new_transaction', tx_info)
            
        except Exception as e:
            print(f"❌ Error processing transaction: {e}")
    
    def _decode_transaction_data(self, data_hex: str) -> Dict[str, Any]:
        """Decode transaction data if possible."""
        try:
            if data_hex == '0x' or len(data_hex) <= 2:
                return {'type': 'empty', 'message': 'No data'}
            
            # Try to decode as UTF-8 (for our encoded test data)
            try:
                hex_data = data_hex[2:]  # Remove '0x' prefix
                decoded_bytes = bytes.fromhex(hex_data)
                decoded_text = decoded_bytes.decode('utf-8')
                
                # Parse our encoded format: "LOINC:code|Result:value|Test:name|..."
                if 'LOINC:' in decoded_text:
                    parts = decoded_text.split('|')
                    parsed_data = {}
                    for part in parts:
                        if ':' in part:
                            key, value = part.split(':', 1)
                            parsed_data[key.lower()] = value
                    
                    return {
                        'type': 'lab_report',
                        'data': parsed_data,
                        'raw': decoded_text
                    }
                else:
                    return {
                        'type': 'text',
                        'message': decoded_text
                    }
                    
            except UnicodeDecodeError:
                return {
                    'type': 'hex',
                    'data': data_hex,
                    'message': f'Binary data ({len(data_hex)-2} hex chars)'
                }
                
        except Exception as e:
            return {
                'type': 'error',
                'message': f'Decode error: {str(e)}'
            }
    
    def _get_category_for_disease(self, disease_type: str) -> str:
        """Get category for a disease type."""
        # Define categories for the geographic config
        categories = {
            'infectious_disease': ['covid_positive', 'covid_negative', 'flu_positive', 'strep_positive'],
            'metabolic': ['a1c_high'],
            'zombie': ['zombie_detected', 'zombie_bite', 'zombie_cure']
        }
        
        # Extract base disease type (remove state prefix)
        base_disease_type = disease_type
        if '_' in disease_type and not disease_type.startswith(('covid_', 'flu_', 'strep_', 'a1c_', 'zombie_')):
            # This is a state-prefixed disease type like 'california_covid_positive'
            parts = disease_type.split('_')
            if len(parts) >= 2:
                base_disease_type = '_'.join(parts[1:])  # Remove state prefix
        
        for category, diseases in categories.items():
            if base_disease_type in diseases:
                return category
        return 'unknown'
    
    def _extract_state_info(self, disease_type: str) -> dict:
        """Extract state/location information from disease type."""
        state_info = {
            'location': None,
            'display_name': None,
            'state_abbr': None,
            'location_type': 'global'
        }
        
        # Check if this is a state-specific disease type (e.g., alabama_covid_positive)
        if '_' in disease_type:
            parts = disease_type.split('_')
            if len(parts) >= 2:
                potential_state = parts[0]
                
                # List of US states (lowercase with underscores)
                us_states = [
                    'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado',
                    'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho',
                    'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana',
                    'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota',
                    'mississippi', 'missouri', 'montana', 'nebraska', 'nevada',
                    'new_hampshire', 'new_jersey', 'new_mexico', 'new_york',
                    'north_carolina', 'north_dakota', 'ohio', 'oklahoma', 'oregon',
                    'pennsylvania', 'rhode_island', 'south_carolina', 'south_dakota',
                    'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington',
                    'west_virginia', 'wisconsin', 'wyoming'
                ]
                
                # Map state abbreviations
                state_abbr_map = {
                    'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR',
                    'california': 'CA', 'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE',
                    'florida': 'FL', 'georgia': 'GA', 'hawaii': 'HI', 'idaho': 'ID',
                    'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA', 'kansas': 'KS',
                    'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
                    'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN',
                    'mississippi': 'MS', 'missouri': 'MO', 'montana': 'MT',
                    'nebraska': 'NE', 'nevada': 'NV', 'new_hampshire': 'NH',
                    'new_jersey': 'NJ', 'new_mexico': 'NM', 'new_york': 'NY',
                    'north_carolina': 'NC', 'north_dakota': 'ND', 'ohio': 'OH',
                    'oklahoma': 'OK', 'oregon': 'OR', 'pennsylvania': 'PA',
                    'rhode_island': 'RI', 'south_carolina': 'SC', 'south_dakota': 'SD',
                    'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT', 'vermont': 'VT',
                    'virginia': 'VA', 'washington': 'WA', 'west_virginia': 'WV',
                    'wisconsin': 'WI', 'wyoming': 'WY'
                }
                
                if potential_state in us_states:
                    state_info.update({
                        'location': potential_state,
                        'display_name': potential_state.replace('_', ' ').title(),
                        'state_abbr': state_abbr_map.get(potential_state, potential_state.upper()[:2]),
                        'location_type': 'state'
                    })
                
                # Check for international locations
                international_countries = [
                    'canada', 'mexico', 'united_kingdom', 'france', 'germany',
                    'italy', 'spain', 'japan', 'south_korea', 'australia'
                ]
                
                if potential_state in international_countries:
                    state_info.update({
                        'location': potential_state,
                        'display_name': potential_state.replace('_', ' ').title(),
                        'location_type': 'international'
                    })
        
        return state_info
    
    def get_sparkline_data(self, disease_type: str) -> List[int]:
        """Get sparkline data for a disease type."""
        data = list(self.historical_data.get(disease_type, []))
        
        # Ensure we have 4 hours of data (pad with zeros if needed)
        while len(data) < 4:
            data.insert(0, 0)
        
        return data[-4:]  # Last 4 hours
    
    def get_minute_sparkline_data(self, disease_type: str) -> List[int]:
        """Get 30-minute sparkline data for a disease type."""
        data = list(self.minute_data.get(disease_type, []))
        
        # Ensure we have 30 minutes of data (pad with zeros if needed)
        while len(data) < 30:
            data.insert(0, 0)
        
        return data[-30:]  # Last 30 minutes
    
    def get_all_historical_data(self) -> Dict[str, List[int]]:
        """Get all historical data for all disease types."""
        return {
            disease_type: self.get_sparkline_data(disease_type)
            for disease_type in self.config.addresses.keys()
        }
    
    def get_all_minute_data(self) -> Dict[str, List[int]]:
        """Get all 30-minute data for all disease types."""
        return {
            disease_type: self.get_minute_sparkline_data(disease_type)
            for disease_type in self.config.addresses.keys()
        }

# Global monitor instance
monitor = None

def create_app():
    """Create and configure the Flask application."""
    global monitor
    
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'epichain_monitor_secret_key'
    
    # Initialize monitor
    monitor = TransactionMonitor()
    
    @app.route('/')
    def index():
        """Main dashboard page."""
        # Create categories for template compatibility
        categories = {
            'infectious_disease': ['covid_positive', 'covid_negative', 'flu_positive', 'strep_positive'],
            'metabolic': ['a1c_high'],
            'zombie': ['zombie_detected', 'zombie_bite', 'zombie_cure']
        }
        
        return render_template('monitor.html', 
                             addresses=monitor.config.addresses,
                             categories=categories,
                             network_name=monitor.config.network_name,
                             explorer_url=monitor.config.explorer_url)
    
    @app.route('/map')
    def us_map():
        """Geographic US map page."""
        return render_template('us_map.html')
    
    @app.route('/api/sparkline/<disease_type>')
    def get_sparkline(disease_type):
        """Get sparkline data for a specific disease type."""
        data = monitor.get_sparkline_data(disease_type)
        return jsonify({'disease_type': disease_type, 'data': data})
    
    @app.route('/api/sparkline/<disease_type>/minutes')
    def get_minute_sparkline(disease_type):
        """Get 30-minute sparkline data for a specific disease type."""
        data = monitor.get_minute_sparkline_data(disease_type)
        return jsonify({'disease_type': disease_type, 'data': data, 'timeframe': '30_minutes'})
    
    @app.route('/api/historical')
    def get_historical():
        """Get all historical data."""
        return jsonify(monitor.get_all_historical_data())
    
    @app.route('/api/historical/minutes')
    def get_minute_historical():
        """Get all 30-minute historical data."""
        return jsonify(monitor.get_all_minute_data())
    
    @app.route('/api/geographic/states')
    def get_state_data():
        """Get geographic data for US states from real blockchain data."""
        state_data = {}
        
        # Get real transaction counts from historical data
        us_states = [
            'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado',
            'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho',
            'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana',
            'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota',
            'mississippi', 'missouri', 'montana', 'nebraska', 'nevada',
            'new_hampshire', 'new_jersey', 'new_mexico', 'new_york',
            'north_carolina', 'north_dakota', 'ohio', 'oklahoma', 'oregon',
            'pennsylvania', 'rhode_island', 'south_carolina', 'south_dakota',
            'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington',
            'west_virginia', 'wisconsin', 'wyoming'
        ]
        
        for state in us_states:
            # Get real counts from blockchain data
            covid_positive_key = f"{state}_covid_positive"
            covid_negative_key = f"{state}_covid_negative"
            zombie_key = f"{state}_zombie_detected"
            
            covid_positive = sum(monitor.historical_data.get(covid_positive_key, []))
            covid_negative = sum(monitor.historical_data.get(covid_negative_key, []))
            zombie_detected = sum(monitor.historical_data.get(zombie_key, []))
            
            state_data[state] = {
                'covid_positive': covid_positive,
                'covid_negative': covid_negative,
                'zombie_detected': zombie_detected,
                'zombie_bite': sum(monitor.historical_data.get(f"{state}_zombie_bite", [])),
                'zombie_cure': sum(monitor.historical_data.get(f"{state}_zombie_cure", [])),
                'name': state.replace('_', ' ').title()
            }
        
        return jsonify(state_data)
    
    @app.route('/api/geographic/international')
    def get_international_data():
        """Get geographic data for international locations from real blockchain data."""
        international_countries = [
            'canada', 'mexico', 'united_kingdom', 'france', 'germany',
            'italy', 'spain', 'japan', 'south_korea', 'australia'
        ]
        
        international_data = {}
        
        for country in international_countries:
            # Get real counts from blockchain data
            covid_positive_key = f"{country}_covid_positive"
            covid_negative_key = f"{country}_covid_negative"
            zombie_key = f"{country}_zombie_detected"
            
            covid_positive = sum(monitor.historical_data.get(covid_positive_key, []))
            covid_negative = sum(monitor.historical_data.get(covid_negative_key, []))
            zombie_detected = sum(monitor.historical_data.get(zombie_key, []))
            
            international_data[country] = {
                'covid_positive': covid_positive,
                'covid_negative': covid_negative,
                'zombie_detected': zombie_detected,
                'zombie_bite': sum(monitor.historical_data.get(f"{country}_zombie_bite", [])),
                'zombie_cure': sum(monitor.historical_data.get(f"{country}_zombie_cure", [])),
                'name': country.replace('_', ' ').title()
            }
        
        return jsonify(international_data)
    
    @app.route('/api/addresses')
    def get_addresses():
        """Get all CDC addresses and configuration."""
        try:
            return jsonify({
                'addresses': monitor.config.addresses,
                'network': monitor.config.network_name,
                'explorer': monitor.config.explorer_url,
                'total_addresses': len(monitor.config.addresses)
            })
        except Exception as e:
            return jsonify({'error': f'Failed to get addresses: {str(e)}'}), 500
    
    @app.route('/api/refresh-blockchain')
    def refresh_blockchain_data():
        """Manually refresh blockchain historical data."""
        try:
            print("🔄 Manual blockchain refresh requested")
            monitor._load_blockchain_history()
            return jsonify({
                'status': 'success',
                'message': 'Blockchain data refreshed successfully',
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to refresh blockchain data: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }), 500
    
    return app

# Initialize SocketIO
socketio = SocketIO(cors_allowed_origins="*", logger=True, engineio_logger=True)

# Initialize SocketIO with event handlers
@socketio.on('connect')
def handle_connect():
    print("🔌 Client connected")
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    print("🔌 Client disconnected")

@socketio.on('test_transaction')
def handle_test_transaction():
    """Handle test transaction from client."""
    print("🧪 Test transaction requested by client")
    
    # Create a fake transaction for testing with state info
    disease_type = 'california_covid_positive'
    state_info = {
        'location': 'california',
        'display_name': 'California',
        'state_abbr': 'CA',
        'location_type': 'state'
    }
    
    test_tx = {
        'hash': '0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef',
        'from': '0xTestLab123456789012345678901234567890123456',
        'to': monitor.config.addresses.get(disease_type, '0x0000'),
        'value_eth': 0.000001,
        'disease_type': disease_type,
        'state_info': state_info,
        'timestamp': datetime.now().isoformat(),
        'explorer_url': f"{monitor.config.explorer_url}/tx/0x1234567890abcdef",
        'decoded_data': {
            'type': 'lab_report',
            'data': {
                'loinc': '94500-6',
                'result': 'Detected',
                'test': 'SARS-CoV-2 RNA Test',
                'lab': 'Test Lab'
            }
        },
        'category': 'infectious_disease'
    }
    
    emit('new_transaction', test_tx)
    print("📡 Test transaction emitted")

def init_socketio(app):
    """Initialize SocketIO with the app."""
    socketio.init_app(app)

if __name__ == '__main__':
    app = create_app()
    init_socketio(app)
    
    # Start monitoring (monitor is now available as global)
    if monitor:
        monitor.start_monitoring(socketio)
    port = 5551
    print("🚀 Starting EpiChain Monitor...")
    print(f"📊 Dashboard: http://localhost:5551/")
    print(f"🗺️ Geographic Map: http://localhost:5551/map")
    socketio.run(app, debug=True, host='0.0.0.0', port=5551)
