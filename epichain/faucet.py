"""
Faucet integration for getting testnet tokens across different networks.
"""

import requests
import time
from typing import Optional, Dict


class MultiNetworkFaucet:
    """Interface for getting testnet tokens from various network faucets."""
    
    FAUCETS = {
        "ethereum_sepolia": {
            "sepoliafaucet": "https://sepoliafaucet.com/",
            "pk910": "https://sepolia-faucet.pk910.de/",
            "infura": "https://www.infura.io/faucet/sepolia",
        },
        "polygon_amoy": {
            "polygon_official": "https://faucet.polygon.technology/",
            "amoy_faucet": "https://www.alchemy.com/faucets/polygon-amoy",
        },
        "polygon_mumbai": {
            "polygon_official": "https://faucet.polygon.technology/",
            "mumbai_faucet": "https://mumbaifaucet.com/",
            "alchemy": "https://mumbaifaucet.com/",
        },
        "bsc_testnet": {
            "binance_official": "https://testnet.binance.org/faucet-smart",
        }
    }
    
    def __init__(self):
        """Initialize faucet client."""
        pass
    
    def request_tokens(self, address: str, network: str = "polygon_mumbai", faucet: str = None) -> dict:
        """
        Request testnet tokens from a faucet.
        
        Note: Most faucets require manual interaction or have rate limits.
        This is a basic implementation that would need to be adapted
        for specific faucet APIs.
        """
        if network not in self.FAUCETS:
            raise ValueError(f"Unknown network: {network}. Available: {list(self.FAUCETS.keys())}")
        
        network_faucets = self.FAUCETS[network]
        
        # Use specified faucet or default to first available
        if faucet and faucet in network_faucets:
            selected_faucet = faucet
            faucet_url = network_faucets[faucet]
        else:
            selected_faucet = list(network_faucets.keys())[0]
            faucet_url = list(network_faucets.values())[0]
        
        # Get currency name for the network
        currency_map = {
            "ethereum_sepolia": "ETH",
            "polygon_amoy": "POL",
            "polygon_mumbai": "MATIC", 
            "bsc_testnet": "BNB"
        }
        currency = currency_map.get(network, "tokens")
        
        print(f"🚰 To get testnet {currency} for {address}:")
        print(f"   Network: {network}")
        print(f"   Faucet: {selected_faucet}")
        print(f"   1. Visit: {faucet_url}")
        print(f"   2. Enter your address: {address}")
        print(f"   3. Complete any required verification (captcha, social media, etc.)")
        print(f"   4. Wait for the transaction to be processed")
        
        # Show additional faucets if available
        if len(network_faucets) > 1:
            print(f"\n   Alternative faucets for {network}:")
            for name, url in network_faucets.items():
                if name != selected_faucet:
                    print(f"   - {name}: {url}")
        
        return {
            "status": "manual_required",
            "address": address,
            "network": network,
            "currency": currency,
            "faucet": selected_faucet,
            "faucet_url": faucet_url,
            "all_faucets": network_faucets,
            "message": f"Manual faucet interaction required for {currency}"
        }
    
    def check_balance_increase(self, wallet, initial_balance: float, timeout: int = 300) -> bool:
        """
        Monitor wallet balance for increase (indicating successful faucet request).
        
        Args:
            wallet: LabWallet instance
            initial_balance: Balance before faucet request
            timeout: Maximum time to wait in seconds
            
        Returns:
            True if balance increased, False if timeout
        """
        start_time = time.time()
        
        print(f"🔍 Monitoring balance for {wallet.address}...")
        currency = getattr(wallet, 'currency', 'tokens')
        print(f"   Initial balance: {initial_balance:.6f} {currency}")
        
        while time.time() - start_time < timeout:
            current_balance = wallet.get_balance()
            
            if current_balance > initial_balance:
                increase = current_balance - initial_balance
                print(f"✅ Balance increased by {increase:.6f} {currency}!")
                print(f"   New balance: {current_balance:.6f} {currency}")
                return True
            
            # Check every 10 seconds
            time.sleep(10)
            print(f"   Current balance: {current_balance:.6f} {currency} (waiting...)")
        
        print(f"⏰ Timeout after {timeout} seconds. Balance unchanged.")
        return False
