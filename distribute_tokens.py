#!/usr/bin/env python3
"""
Distribute testnet tokens from faucet wallets to main address.
Run this after requesting tokens from faucets.
"""

import os
import sys
import json
from web3 import Web3
from eth_account import Account

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from epichain.config import CDCConfig

def distribute_tokens():
    """Distribute tokens from all faucet wallets to main address."""
    
    # Load configuration
    config = CDCConfig()
    w3 = Web3(Web3.HTTPProvider(config.rpc_url))
    
    # Check connection
    if not w3.is_connected():
        print("❌ Failed to connect to network")
        return
    
    print(f"🌐 Connected to {config.network_name}")
    
    # Load faucet wallets
    try:
        with open('faucet_wallets.json', 'r') as f:
            wallets = json.load(f)
    except FileNotFoundError:
        print("❌ faucet_wallets.json not found. Run generate_faucet_wallets.py first.")
        return
    
    target_address = "0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf"
    total_distributed = 0
    
    print(f"🎯 Target address: {target_address}")
    print("=" * 50)
    
    for wallet in wallets:
        try:
            address = wallet['address']
            private_key = wallet['private_key']
            
            # Check balance
            balance_wei = w3.eth.get_balance(address)
            balance_eth = float(w3.from_wei(balance_wei, 'ether'))  # Convert to float
            
            print(f"💳 Wallet {wallet['index']}: {address}")
            print(f"   Balance: {balance_eth:.6f} {config.currency}")
            
            if balance_eth < 0.001:  # Less than 0.001 ETH
                print(f"   ⚠️ Insufficient balance to transfer")
                continue
            
            # Create transaction with ultra-low cost optimization
            nonce = w3.eth.get_transaction_count(address)
            
            # Use ultra-low gas price (1 gwei minimum)
            try:
                current_gas_price = w3.eth.gas_price
                gas_price = max(int(current_gas_price * 1.01), w3.to_wei('1', 'gwei'))  # 1% buffer, 1 gwei min
            except:
                gas_price = w3.to_wei('1', 'gwei')  # Fallback to 1 gwei
            
            # Use simple gas limit for transfer
            gas_limit = 21000
            
            # Calculate max transfer amount after gas costs
            gas_cost_eth = float(w3.from_wei(gas_limit * gas_price, 'ether'))
            max_transfer = balance_eth - gas_cost_eth - 0.00001  # Small safety buffer
            
            if max_transfer <= 0:
                print(f"   ⚠️ Not enough balance after gas costs (need {gas_cost_eth:.6f} for gas)")
                continue
            
            transfer_amount = max_transfer
            
            transaction = {
                'to': target_address,
                'value': w3.to_wei(transfer_amount, 'ether'),
                'gas': gas_limit,
                'gasPrice': gas_price,
                'nonce': nonce,
                'chainId': config.chain_id
            }
            
            print(f"   💰 Transferring: {transfer_amount:.6f} POL")
            print(f"   ⛽ Gas cost: {gas_cost_eth:.6f} POL ({w3.from_wei(gas_price, 'gwei')} gwei)")
            
            # Sign and send transaction
            signed_txn = w3.eth.account.sign_transaction(transaction, private_key)
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            print(f"   ✅ Sent {transfer_amount:.6f} {config.currency}")
            print(f"   🔗 TX: {config.explorer_url}/tx/{tx_hash.hex()}")
            
            total_distributed += transfer_amount
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    print("=" * 50)
    print(f"💰 Total distributed: {total_distributed:.6f} {config.currency}")
    print(f"🎯 To address: {target_address}")

if __name__ == "__main__":
    distribute_tokens()
