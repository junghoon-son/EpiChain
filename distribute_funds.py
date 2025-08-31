#!/usr/bin/env python3
"""
💰 Fund Distribution Script for EpiChain Geographic Addresses

Distributes funds from the main wallet to all state and international addresses
for testing purposes.
"""

import time
import json
from web3 import Web3
from epichain.wallet import LabWallet
from epichain.config import CDCConfig

class FundDistributor:
    """Distribute funds to geographic addresses."""
    
    def __init__(self):
        """Initialize the fund distributor."""
        self.config = CDCConfig()
        self.wallet = LabWallet()
        
        # Load the generated addresses
        self.load_generated_addresses()
        
        # Initialize Web3 connection
        self.web3 = Web3(Web3.HTTPProvider(self.config.rpc_url))
        
        # Add POA middleware for Polygon
        from web3.middleware import geth_poa_middleware
        self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        print(f"🌐 Connected to {self.config.network_name}")
        print(f"💰 Main wallet: {self.wallet.address}")
        print(f"💳 Balance: {self.get_balance(self.wallet.address)} {self.config.currency}")
    
    def load_generated_addresses(self):
        """Load the generated geographic addresses."""
        try:
            with open('all_addresses.json', 'r') as f:
                self.addresses = json.load(f)
            print(f"✅ Loaded {len(self.addresses)} locations with addresses")
        except FileNotFoundError:
            print("❌ all_addresses.json not found. Please run generate_state_addresses.py first.")
            exit(1)
    
    def get_balance(self, address: str) -> float:
        """Get balance of an address in native currency."""
        balance_wei = self.web3.eth.get_balance(address)
        balance_eth = self.web3.from_wei(balance_wei, 'ether')
        return float(balance_eth)
    
    def send_funds(self, to_address: str, amount_eth: float) -> str:
        """Send funds to an address."""
        try:
            # Get current gas price
            gas_price = self.web3.eth.gas_price
            
            # Prepare transaction with proper nonce to avoid "nonce too low" errors
            nonce = self.web3.eth.get_transaction_count(self.wallet.address, 'pending')
            transaction = {
                'to': to_address,
                'value': self.web3.to_wei(amount_eth, 'ether'),
                'gas': 21000,  # Standard gas limit for simple transfer
                'gasPrice': gas_price,
                'nonce': nonce,
                'chainId': self.config.chain_id
            }
            
            # Sign transaction
            signed_txn = self.web3.eth.account.sign_transaction(transaction, self.wallet.private_key)
            
            # Send transaction
            tx_hash = self.web3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            return tx_hash.hex()
            
        except Exception as e:
            print(f"❌ Error sending funds to {to_address}: {e}")
            return None
    
    def distribute_to_all_addresses(self, amount_per_address: float = 0.01):
        """Distribute funds to all generated addresses."""
        print(f"\n💰 Starting fund distribution...")
        print(f"📊 Amount per address: {amount_per_address} {self.config.currency}")
        print("=" * 60)
        
        # Calculate total needed
        total_addresses = sum(len(location_addresses) for location_addresses in self.addresses.values())
        total_needed = total_addresses * amount_per_address
        
        # Check if we have enough funds
        current_balance = self.get_balance(self.wallet.address)
        if current_balance < total_needed:
            print(f"⚠️ Warning: Need {total_needed} {self.config.currency} but only have {current_balance}")
            print(f"💡 Consider reducing amount per address or getting more funds from faucet")
            
            response = input("Continue anyway? (y/n): ").lower()
            if response != 'y':
                print("❌ Distribution cancelled")
                return
        
        successful_transfers = 0
        failed_transfers = 0
        
        # Distribute to each location
        for location, location_addresses in self.addresses.items():
            print(f"\n📍 {location.replace('_', ' ').title()}:")
            
            for disease_type, address in location_addresses.items():
                print(f"   💸 {disease_type}: {address[:10]}...", end=" ")
                
                # Check if address already has funds
                current_balance = self.get_balance(address)
                if current_balance > amount_per_address:
                    print(f"✅ Already funded ({current_balance:.4f} {self.config.currency})")
                    continue
                
                # Send funds
                tx_hash = self.send_funds(address, amount_per_address)
                
                if tx_hash:
                    print(f"✅ Sent! TX: {tx_hash[:10]}...")
                    successful_transfers += 1
                else:
                    print("❌ Failed")
                    failed_transfers += 1
                
                # Small delay to avoid nonce issues
                time.sleep(1)
        
        print(f"\n📊 Distribution Summary:")
        print(f"   ✅ Successful: {successful_transfers}")
        print(f"   ❌ Failed: {failed_transfers}")
        print(f"   💰 Total sent: {successful_transfers * amount_per_address:.4f} {self.config.currency}")
        
        # Show final balance
        final_balance = self.get_balance(self.wallet.address)
        print(f"   💳 Remaining balance: {final_balance:.4f} {self.config.currency}")
    
    def distribute_to_states_only(self, amount_per_address: float = 0.01):
        """Distribute funds only to US state addresses."""
        print(f"\n🇺🇸 Distributing to US states only...")
        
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
        
        successful_transfers = 0
        
        for state in us_states:
            if state in self.addresses:
                print(f"\n📍 {state.replace('_', ' ').title()}:")
                
                for disease_type, address in self.addresses[state].items():
                    print(f"   💸 {disease_type}: {address[:10]}...", end=" ")
                    
                    tx_hash = self.send_funds(address, amount_per_address)
                    
                    if tx_hash:
                        print(f"✅ TX: {tx_hash[:10]}...")
                        successful_transfers += 1
                    else:
                        print("❌ Failed")
                    
                    time.sleep(1)
        
        print(f"\n✅ US states funding complete: {successful_transfers} transfers")
    
    def distribute_to_international_only(self, amount_per_address: float = 0.01):
        """Distribute funds only to international addresses."""
        print(f"\n🌍 Distributing to international locations only...")
        
        international = ['canada', 'mexico', 'united_kingdom', 'france', 'germany', 
                        'italy', 'spain', 'japan', 'south_korea', 'australia']
        
        successful_transfers = 0
        
        for country in international:
            if country in self.addresses:
                print(f"\n📍 {country.replace('_', ' ').title()}:")
                
                for disease_type, address in self.addresses[country].items():
                    print(f"   💸 {disease_type}: {address[:10]}...", end=" ")
                    
                    tx_hash = self.send_funds(address, amount_per_address)
                    
                    if tx_hash:
                        print(f"✅ TX: {tx_hash[:10]}...")
                        successful_transfers += 1
                    else:
                        print("❌ Failed")
                    
                    time.sleep(1)
        
        print(f"\n✅ International funding complete: {successful_transfers} transfers")
    
    def check_all_balances(self):
        """Check balances of all generated addresses."""
        print(f"\n💳 Checking all address balances...")
        print("=" * 60)
        
        total_distributed = 0
        funded_addresses = 0
        
        for location, location_addresses in self.addresses.items():
            print(f"\n📍 {location.replace('_', ' ').title()}:")
            
            for disease_type, address in location_addresses.items():
                balance = self.get_balance(address)
                total_distributed += balance
                
                if balance > 0:
                    funded_addresses += 1
                    print(f"   💰 {disease_type}: {balance:.6f} {self.config.currency}")
                else:
                    print(f"   💸 {disease_type}: 0 {self.config.currency}")
        
        print(f"\n📊 Summary:")
        print(f"   💰 Total distributed: {total_distributed:.6f} {self.config.currency}")
        print(f"   📍 Funded addresses: {funded_addresses}")
        print(f"   💳 Main wallet: {self.get_balance(self.wallet.address):.6f} {self.config.currency}")

def main():
    """Main function for fund distribution."""
    print("💰 Welcome to the EpiChain Fund Distributor! 💸")
    print("=" * 50)
    
    distributor = FundDistributor()
    
    while True:
        print("\nChoose distribution option:")
        print("1. 🌍 Distribute to ALL addresses (states + international)")
        print("2. 🇺🇸 Distribute to US states only")
        print("3. 🌎 Distribute to international only")
        print("4. 💳 Check all balances")
        print("5. ⚙️ Custom amount distribution")
        print("6. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            amount = float(input(f"Amount per address (default 0.01 {distributor.config.currency}): ") or "0.01")
            distributor.distribute_to_all_addresses(amount)
            
        elif choice == "2":
            amount = float(input(f"Amount per address (default 0.01 {distributor.config.currency}): ") or "0.01")
            distributor.distribute_to_states_only(amount)
            
        elif choice == "3":
            amount = float(input(f"Amount per address (default 0.01 {distributor.config.currency}): ") or "0.01")
            distributor.distribute_to_international_only(amount)
            
        elif choice == "4":
            distributor.check_all_balances()
            
        elif choice == "5":
            amount = float(input(f"Enter custom amount per address: "))
            scope = input("Distribute to (all/states/international): ").lower()
            
            if scope == "all":
                distributor.distribute_to_all_addresses(amount)
            elif scope == "states":
                distributor.distribute_to_states_only(amount)
            elif scope == "international":
                distributor.distribute_to_international_only(amount)
            else:
                print("❌ Invalid scope")
                
        elif choice == "6":
            print("💰 Fund distribution complete! Happy testing! 🎯")
            break
            
        else:
            print("❌ Invalid choice. Try again!")

if __name__ == "__main__":
    main()
