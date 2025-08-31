#!/usr/bin/env python3
"""
Helper script to organize faucet requests.
Provides formatted lists and instructions for manual faucet requests.
"""

import json
import webbrowser
import time

def load_wallets():
    """Load faucet wallets from JSON file."""
    try:
        with open('faucet_wallets.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ faucet_wallets.json not found. Run generate_faucet_wallets.py first.")
        return []

def print_formatted_addresses():
    """Print addresses in various formats for easy copying."""
    wallets = load_wallets()
    if not wallets:
        return
    
    print("📋 Wallet Addresses for Faucet Requests")
    print("=" * 50)
    
    print("\n📝 One per line (for copy/paste):")
    for wallet in wallets:
        print(wallet['address'])
    
    print("\n📝 Numbered list:")
    for wallet in wallets:
        print(f"{wallet['index']:2d}. {wallet['address']}")
    
    print("\n📝 Comma separated:")
    addresses = [w['address'] for w in wallets]
    print(", ".join(addresses))

def open_faucets():
    """Open faucet websites in browser."""
    faucet_urls = [
        "https://faucet.polygon.technology/",
        "https://www.alchemy.com/faucets/polygon-amoy",
        "https://faucet.quicknode.com/polygon/amoy",
    ]
    
    print("🌐 Opening faucet websites...")
    for url in faucet_urls:
        print(f"   Opening: {url}")
        webbrowser.open(url)
        time.sleep(1)  # Small delay between opens

def batch_request_instructions():
    """Provide instructions for efficient batch requesting."""
    wallets = load_wallets()
    if not wallets:
        return
    
    print("\n🚀 Efficient Faucet Request Strategy")
    print("=" * 50)
    
    print("1. 📊 Primary Faucet (Polygon Official):")
    print("   • https://faucet.polygon.technology/")
    print("   • Usually gives 0.001-0.01 MATIC per request")
    print("   • 24-hour cooldown per address")
    
    print("\n2. 🔄 Alternative Faucets:")
    print("   • https://www.alchemy.com/faucets/polygon-amoy")
    print("   • https://faucet.quicknode.com/polygon/amoy")
    print("   • May have different limits and requirements")
    
    print("\n3. 📅 Request Schedule:")
    print("   • Start with all 10 addresses on primary faucet")
    print("   • Move to alternative faucets for same addresses")
    print("   • Return next day for another round")
    
    print("\n4. 💡 Pro Tips:")
    print("   • Keep browser tabs open for all faucets")
    print("   • Copy addresses in batches")
    print("   • Use different browsers/IPs if blocked")
    print("   • Some faucets require social media connection")
    
    print(f"\n🎯 Target: Collect tokens for all {len(wallets)} addresses")
    print(f"🏆 Goal: Transfer everything to 0x4e1BFECACF00C72D409cfDdCb5fb62263bcC7bcf")

def main():
    """Main function with interactive menu."""
    print("🚰 Faucet Request Helper")
    print("=" * 30)
    
    while True:
        print("\nChoose an option:")
        print("1. 📋 Show formatted addresses")
        print("2. 🌐 Open faucet websites")
        print("3. 📚 Show request instructions")
        print("4. 💰 Check balances")
        print("5. 🚪 Exit")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            print_formatted_addresses()
        elif choice == '2':
            open_faucets()
        elif choice == '3':
            batch_request_instructions()
        elif choice == '4':
            import subprocess
            subprocess.run(['python', 'check_faucet_balances.py'])
        elif choice == '5':
            print("👋 Happy faucet hunting!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
