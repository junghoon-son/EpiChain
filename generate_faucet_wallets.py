#!/usr/bin/env python3
"""
Generate multiple wallet addresses for testnet token requests.
Then distribute tokens to main wallet address.
"""

import os
import sys
from web3 import Web3
from eth_account import Account
import json

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from epichain.config import CDCConfig
from epichain.wallet import LabWallet

def generate_faucet_wallets(num_wallets=5):
    """Generate multiple wallets for faucet requests."""
    print("🔑 Generating Faucet Wallets for Testnet Tokens")
    print("=" * 50)
    
    wallets = []
    
    for i in range(num_wallets):
        # Generate new wallet
        account = Account.create()
        wallet_info = {
            'index': i + 1,
            'address': account.address,
            'private_key': account.key.hex(),
        }
        wallets.append(wallet_info)
        
        print(f"💳 Wallet {i+1}:")
        print(f"   Address: {wallet_info['address']}")
        print(f"   Private Key: {wallet_info['private_key']}")
        print()
    
    # Save wallets to file
    with open('faucet_wallets.json', 'w') as f:
        json.dump(wallets, f, indent=2)
    
    print(f"✅ Generated {num_wallets} wallets")
    print(f"💾 Saved to: faucet_wallets.json")
    
    return wallets

def print_faucet_instructions(wallets):
    """Print instructions for requesting testnet tokens."""
    try:
        config = CDCConfig()
        print("\n🚰 Testnet Faucet Instructions")
        print("=" * 50)
        
        print(f"Network: {config.network_name}")
        print(f"Chain ID: {config.chain_id}")
        
        faucets = config.network_config.get('faucets', [])
        if faucets:
            print(f"\n🔗 Available Faucets:")
            for faucet in faucets:
                print(f"   • {faucet}")
        
        print(f"\n📋 Request tokens for these addresses:")
        for wallet in wallets:
            print(f"   {wallet['index']}. {wallet['address']}")
        
        print(f"\n🎯 Main Target Address: 0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf")
        
    except Exception as e:
        print(f"⚠️ Could not load config: {e}")

def create_distribution_script(wallets, target_address="0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf"):
    """Create a script to distribute tokens from faucet wallets to main address."""
    
    script_content = f'''#!/usr/bin/env python3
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
    
    print(f"🌐 Connected to {{config.network_name}}")
    
    # Load faucet wallets
    try:
        with open('faucet_wallets.json', 'r') as f:
            wallets = json.load(f)
    except FileNotFoundError:
        print("❌ faucet_wallets.json not found. Run generate_faucet_wallets.py first.")
        return
    
    target_address = "{target_address}"
    total_distributed = 0
    
    print(f"🎯 Target address: {{target_address}}")
    print("=" * 50)
    
    for wallet in wallets:
        try:
            address = wallet['address']
            private_key = wallet['private_key']
            
            # Check balance
            balance_wei = w3.eth.get_balance(address)
            balance_eth = w3.from_wei(balance_wei, 'ether')
            
            print(f"💳 Wallet {{wallet['index']}}: {{address}}")
            print(f"   Balance: {{balance_eth:.6f}} {{config.currency}}")
            
            if balance_eth < 0.001:  # Less than 0.001 ETH
                print(f"   ⚠️ Insufficient balance to transfer")
                continue
            
            # Reserve some for gas (estimate ~0.0001 ETH for gas)
            gas_reserve = 0.0001
            transfer_amount = balance_eth - gas_reserve
            
            if transfer_amount <= 0:
                print(f"   ⚠️ Not enough balance after gas reserve")
                continue
            
            # Create transaction
            nonce = w3.eth.get_transaction_count(address)
            
            # Estimate gas
            gas_estimate = w3.eth.estimate_gas({{
                'to': target_address,
                'from': address,
                'value': w3.to_wei(transfer_amount, 'ether')
            }})
            
            gas_price = w3.eth.gas_price
            
            transaction = {{
                'to': target_address,
                'value': w3.to_wei(transfer_amount, 'ether'),
                'gas': gas_estimate,
                'gasPrice': gas_price,
                'nonce': nonce,
                'chainId': config.chain_id
            }}
            
            # Sign and send transaction
            signed_txn = w3.eth.account.sign_transaction(transaction, private_key)
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            print(f"   ✅ Sent {{transfer_amount:.6f}} {{config.currency}}")
            print(f"   🔗 TX: {{config.explorer_url}}/tx/{{tx_hash.hex()}}")
            
            total_distributed += transfer_amount
            
        except Exception as e:
            print(f"   ❌ Error: {{e}}")
        
        print()
    
    print("=" * 50)
    print(f"💰 Total distributed: {{total_distributed:.6f}} {{config.currency}}")
    print(f"🎯 To address: {{target_address}}")

if __name__ == "__main__":
    distribute_tokens()
'''
    
    with open('distribute_tokens.py', 'w') as f:
        f.write(script_content)
    
    print(f"📝 Created distribution script: distribute_tokens.py")

def main():
    """Main function to generate wallets and instructions."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate faucet wallets for testnet tokens')
    parser.add_argument('--count', type=int, default=5, help='Number of wallets to generate (default: 5)')
    parser.add_argument('--target', type=str, default='0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf', 
                       help='Target address to send tokens to')
    
    args = parser.parse_args()
    
    # Generate wallets
    wallets = generate_faucet_wallets(args.count)
    
    # Print faucet instructions
    print_faucet_instructions(wallets)
    
    # Create distribution script
    create_distribution_script(wallets, args.target)
    
    print("\n🚀 Next Steps:")
    print("1. Request testnet tokens for each generated address using the faucets")
    print("2. Wait for tokens to arrive (usually 1-5 minutes)")
    print("3. Run: python distribute_tokens.py")
    print("4. Check your main wallet balance")
    
    print(f"\n💡 Pro tip: Some faucets have daily limits, so spread requests over time")
    print(f"🔄 You can run this script multiple times to generate more wallets")

if __name__ == "__main__":
    main()
