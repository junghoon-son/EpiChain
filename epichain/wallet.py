"""
Wallet management for EpiChain lab reporting system.
Handles private key storage, wallet creation, and balance checking.
"""

import os
from eth_account import Account
from web3 import Web3
from typing import Optional, List
import json


class LabWallet:
    """Manages lab wallet for disease reporting transactions."""
    
    def __init__(self, private_key: Optional[str] = None, rpc_url: str = None, rpc_fallbacks: List[str] = None, connect: bool = True):
        """Initialize wallet with private key and RPC connection."""
        if private_key:
            self.account = Account.from_key(private_key)
        else:
            self.account = None
            
        self.rpc_url = rpc_url or os.getenv("RPC_URL", "https://sepolia.infura.io/v3/demo")
        self.rpc_fallbacks = rpc_fallbacks or []
        
        if connect:
            self.w3 = self._connect_to_rpc()
            if not self.w3 or not self.w3.is_connected():
                raise ConnectionError(f"Failed to connect to any RPC endpoint")
        else:
            self.w3 = None
    
    def _connect_to_rpc(self) -> Optional[Web3]:
        """Try to connect to RPC with fallbacks."""
        # Try primary RPC first
        rpc_urls = [self.rpc_url] + self.rpc_fallbacks
        
        for rpc_url in rpc_urls:
            try:
                print(f"🔄 Trying RPC: {rpc_url}")
                w3 = Web3(Web3.HTTPProvider(rpc_url))
                if w3.is_connected():
                    print(f"✅ Connected to: {rpc_url}")
                    self.rpc_url = rpc_url  # Update to working RPC
                    return w3
                else:
                    print(f"❌ Failed to connect to: {rpc_url}")
            except Exception as e:
                print(f"❌ Error connecting to {rpc_url}: {e}")
                continue
        
        return None
    
    @classmethod
    def create_new_wallet(cls, rpc_url: str = None) -> 'LabWallet':
        """Create a new random wallet for a lab."""
        account = Account.create()
        return cls(private_key=account.key.hex(), rpc_url=rpc_url, connect=False)
    
    @classmethod
    def from_private_key(cls, private_key: str, rpc_url: str = None, rpc_fallbacks: List[str] = None) -> 'LabWallet':
        """Load wallet from existing private key."""
        return cls(private_key=private_key, rpc_url=rpc_url, rpc_fallbacks=rpc_fallbacks)
    
    @property
    def address(self) -> str:
        """Get wallet address."""
        if not self.account:
            raise ValueError("No account loaded")
        return self.account.address
    
    @property
    def private_key(self) -> str:
        """Get private key (be careful with this!)."""
        if not self.account:
            raise ValueError("No account loaded")
        return self.account.key.hex()
    
    def get_balance(self) -> float:
        """Get ETH balance in the wallet."""
        if not self.account:
            raise ValueError("No account loaded")
        
        if not self.w3:
            # Connect if not already connected
            self.w3 = self._connect_to_rpc()
            if not self.w3 or not self.w3.is_connected():
                raise ConnectionError(f"Failed to connect to any RPC endpoint")
        
        balance_wei = self.w3.eth.get_balance(self.account.address)
        return self.w3.from_wei(balance_wei, 'ether')
    
    def save_to_file(self, filepath: str, password: str = None):
        """Save wallet to encrypted JSON file."""
        if not self.account:
            raise ValueError("No account loaded")
        
        if password:
            # Create encrypted keystore
            encrypted = Account.encrypt(self.account.key, password)
            with open(filepath, 'w') as f:
                json.dump(encrypted, f)
        else:
            # Save plaintext (NOT recommended for production)
            wallet_data = {
                "address": self.account.address,
                "private_key": self.account.key.hex()
            }
            with open(filepath, 'w') as f:
                json.dump(wallet_data, f)
    
    @classmethod
    def load_from_file(cls, filepath: str, password: str = None, rpc_url: str = None) -> 'LabWallet':
        """Load wallet from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        if password and 'crypto' in data:
            # Decrypt keystore
            private_key = Account.decrypt(data, password)
            return cls(private_key=private_key.hex(), rpc_url=rpc_url)
        elif 'private_key' in data:
            # Load plaintext
            return cls(private_key=data['private_key'], rpc_url=rpc_url)
        else:
            raise ValueError("Invalid wallet file format")
    
    def __str__(self):
        """String representation of wallet."""
        if self.account:
            balance = self.get_balance()
            return f"LabWallet(address={self.address}, balance={balance:.6f} ETH)"
        return "LabWallet(no account loaded)"
