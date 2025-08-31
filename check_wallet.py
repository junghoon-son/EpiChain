#!/usr/bin/env python3
"""
Quick wallet balance checker for EpiChain
"""

from web3 import Web3
from epichain.wallet import LabWallet
from epichain.config import CDCConfig

def check_wallet():
    config = CDCConfig()
    wallet = LabWallet()
    
    # Initialize Web3 connection
    web3 = Web3(Web3.HTTPProvider(config.rpc_url))
    
    # Add POA middleware for Polygon
    from web3.middleware import geth_poa_middleware
    web3.middleware_onion.inject(geth_poa_middleware, layer=0)
    
    # Get balance
    balance_wei = web3.eth.get_balance(wallet.address)
    balance_eth = web3.from_wei(balance_wei, 'ether')
    
    print(f"🌐 Network: {config.network_name}")
    print(f"💰 Wallet: {wallet.address}")
    print(f"💳 Balance: {balance_eth} {config.currency}")
    
    # Calculate how much we can distribute
    total_addresses = 180  # 60 locations × 3 addresses each
    recommended_amount = 0.01  # per address
    total_needed = total_addresses * recommended_amount
    
    print(f"\n📊 Fund Distribution Analysis:")
    print(f"   📍 Total addresses: {total_addresses}")
    print(f"   💸 Recommended per address: {recommended_amount} {config.currency}")
    print(f"   💰 Total needed: {total_needed} {config.currency}")
    
    if balance_eth >= total_needed:
        print(f"   ✅ Sufficient funds for full distribution!")
    else:
        print(f"   ⚠️ Need {total_needed - balance_eth:.4f} more {config.currency}")
        print(f"   💡 Consider using faucet: {config.network_config.get('faucets', ['N/A'])[0]}")

if __name__ == "__main__":
    check_wallet()
