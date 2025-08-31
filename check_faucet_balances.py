#!/usr/bin/env python3
"""
Check balances of all faucet wallets and main wallet.
"""

import os
import sys
import json
from web3 import Web3

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from epichain.config import CDCConfig

def check_balances():
    """Check balances of all wallets."""
    
    # Load configuration
    config = CDCConfig()
    w3 = Web3(Web3.HTTPProvider(config.rpc_url))
    
    # Check connection
    if not w3.is_connected():
        print("❌ Failed to connect to network")
        return
    
    print(f"🌐 Connected to {config.network_name}")
    print("💰 Wallet Balance Report")
    print("=" * 60)
    
    total_faucet_balance = 0
    
    # Load faucet wallets
    try:
        with open('faucet_wallets.json', 'r') as f:
            wallets = json.load(f)
        
        print("🚰 Faucet Wallets:")
        for wallet in wallets:
            address = wallet['address']
            balance_wei = w3.eth.get_balance(address)
            balance_eth = float(w3.from_wei(balance_wei, 'ether'))  # Convert to float
            total_faucet_balance += balance_eth
            
            status = "✅ Ready" if balance_eth > 0.001 else "⏳ Waiting" if balance_eth > 0 else "🔴 Empty"
            print(f"   {wallet['index']:2d}. {address} | {balance_eth:8.6f} MATIC | {status}")
        
    except FileNotFoundError:
        print("⚠️ faucet_wallets.json not found. Run generate_faucet_wallets.py first.")
        return
    
    print("-" * 60)
    print(f"📊 Total Faucet Balance: {total_faucet_balance:.6f} MATIC")
    
    # Check main wallet
    main_address = "0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf"
    main_balance_wei = w3.eth.get_balance(main_address)
    main_balance_eth = float(w3.from_wei(main_balance_wei, 'ether'))  # Convert to float
    
    print(f"\n🎯 Main Wallet:")
    print(f"   Address: {main_address}")
    print(f"   Balance: {main_balance_eth:.6f} MATIC")
    
    # Summary
    potential_total = total_faucet_balance + main_balance_eth
    print(f"\n📈 Potential Total After Distribution: {potential_total:.6f} MATIC")
    
    # Ready status
    ready_wallets = [w for w in wallets if float(w3.from_wei(w3.eth.get_balance(w['address']), 'ether')) > 0.001]
    print(f"🚀 Ready to distribute: {len(ready_wallets)}/{len(wallets)} wallets")
    
    if len(ready_wallets) > 0:
        print(f"💡 Run 'python distribute_tokens.py' to consolidate funds")

if __name__ == "__main__":
    check_balances()
