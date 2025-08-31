"""
Configuration management for CDC addresses and disease types.
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv


class NetworkConfig:
    """Network configurations for different blockchains."""
    
    NETWORKS = {
        "ethereum_sepolia": {
            "name": "Ethereum Sepolia Testnet",
            "rpc_url": "https://sepolia.infura.io/v3/demo",
            "chain_id": 11155111,
            "currency": "ETH",
            "explorer": "https://sepolia.etherscan.io",
            "faucets": ["https://sepoliafaucet.com/", "https://sepolia-faucet.pk910.de/"],
            "cost_estimate": "High (~$1-5 per tx)",
        },
        "polygon_amoy": {
            "name": "Polygon Amoy Testnet", 
            "rpc_url": "https://rpc-amoy.polygon.technology/",
            "rpc_fallbacks": [
                "https://polygon-amoy.g.alchemy.com/v2/demo",
                "https://polygon-testnet.public.blastapi.io",
                "https://endpoints.omniatech.io/v1/matic/amoy/public"
            ],
            "chain_id": 80002,
            "currency": "POL",
            "explorer": "https://amoy.polygonscan.com",
            "faucets": ["https://faucet.polygon.technology/"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx)",
        },
        "polygon_mumbai": {
            "name": "Polygon Mumbai Testnet (DEPRECATED)", 
            "rpc_url": "https://polygon-testnet.public.blastapi.io",
            "rpc_fallbacks": [
                "https://polygon-mumbai.blockpi.network/v1/rpc/public",
                "https://endpoints.omniatech.io/v1/matic/mumbai/public",
                "https://polygontestapi.terminet.io/rpc"
            ],
            "chain_id": 80001,
            "currency": "MATIC",
            "explorer": "https://mumbai.polygonscan.com",
            "faucets": ["https://mumbaifaucet.com/"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx) - DEPRECATED",
        },
        "polygon_mainnet": {
            "name": "Polygon Mainnet",
            "rpc_url": "https://polygon-rpc.com",
            "chain_id": 137,
            "currency": "MATIC", 
            "explorer": "https://polygonscan.com",
            "faucets": [],
            "cost_estimate": "Low (~$0.01-0.1 per tx)",
        },
        "bsc_testnet": {
            "name": "Binance Smart Chain Testnet",
            "rpc_url": "https://data-seed-prebsc-1-s1.binance.org:8545",
            "chain_id": 97,
            "currency": "BNB",
            "explorer": "https://testnet.bscscan.com",
            "faucets": ["https://testnet.binance.org/faucet-smart"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx)",
        }
    }
    
    @classmethod
    def get_network(cls, network_name: str) -> Dict:
        """Get network configuration by name."""
        if network_name not in cls.NETWORKS:
            raise ValueError(f"Unknown network: {network_name}. Available: {list(cls.NETWORKS.keys())}")
        return cls.NETWORKS[network_name]
    
    @classmethod
    def list_networks(cls) -> list:
        """List all available networks."""
        return list(cls.NETWORKS.keys())


class CDCConfig:
    """Manages CDC addresses and disease reporting configuration."""
    
    # Default CDC addresses organized by category
    DEFAULT_ADDRESSES = {
        "infectious_disease": {
            "covid_positive": "0x0A51daAdb4bB621Ffc1A3EBD962E7c4C60A43b32",
            "covid_negative": "0xe1423AB0f0c22E0986708bEf9a8Af9f403d33672",
            "flu_positive": "0x651aeD774dFeC2455283e6D85f4B783bDeF58C11",
            "strep_positive": "0xEfaacec157D7D189F73FB3F283cb5f4B16C32145",
            "zombie_detected": "0x1234567890123456789012345678901234567890",
            "zombie_bite": "0x2345678901234567890123456789012345678901",
            "zombie_cure": "0x3456789012345678901234567890123456789012",
        },
        "metabolic": {
            "a1c_high": "0x7c0C6a72CC08933Cf23961e05cDF7697df0Bd172",
        }
    }
    
    def __init__(self, config_file: Optional[str] = None, network: str = "polygon_amoy"):
        """Initialize CDC configuration."""
        if config_file:
            load_dotenv(config_file)
        else:
            load_dotenv()  # Load from .env file if it exists
        
        # Load network configuration
        self.network_name = os.getenv("NETWORK", network)
        self.network_config = NetworkConfig.get_network(self.network_name)
        
        self.addresses = self._load_addresses()
        self.categories = self._organize_by_categories()
        self.rpc_url = os.getenv("RPC_URL", self.network_config["rpc_url"])
        self.chain_id = int(os.getenv("CHAIN_ID", str(self.network_config["chain_id"])))
        
    def _load_addresses(self) -> Dict[str, str]:
        """Load CDC addresses from environment or use defaults."""
        addresses = {}
        
        # Flatten the categorized addresses for backward compatibility
        for category, disease_addresses in self.DEFAULT_ADDRESSES.items():
            for disease_type, address in disease_addresses.items():
                env_key = f"CDC_{disease_type.upper()}_ADDRESS"
                addresses[disease_type] = os.getenv(env_key, address)
        
        return addresses
    
    def _organize_by_categories(self) -> Dict[str, Dict[str, str]]:
        """Organize addresses by categories."""
        categories = {}
        
        for category, disease_addresses in self.DEFAULT_ADDRESSES.items():
            if disease_addresses:  # Skip empty categories
                categories[category] = {}
                for disease_type, address in disease_addresses.items():
                    # Use the loaded address (which might be overridden by env vars)
                    categories[category][disease_type] = self.addresses.get(disease_type, address)
        
        return categories
    
    def get_address(self, disease_type: str) -> str:
        """Get CDC address for a specific disease type."""
        if disease_type not in self.addresses:
            raise ValueError(f"Unknown disease type: {disease_type}. Available: {list(self.addresses.keys())}")
        
        return self.addresses[disease_type]
    
    def add_disease_type(self, disease_type: str, address: str):
        """Add a new disease type and CDC address."""
        self.addresses[disease_type] = address
    
    def list_disease_types(self) -> list:
        """List all available disease types."""
        return list(self.addresses.keys())
    
    def update_address(self, disease_type: str, new_address: str):
        """Update CDC address for a disease type."""
        if disease_type not in self.addresses:
            raise ValueError(f"Unknown disease type: {disease_type}")
        
        self.addresses[disease_type] = new_address
    
    @property
    def currency(self) -> str:
        """Get network currency symbol."""
        return self.network_config["currency"]
    
    @property 
    def explorer_url(self) -> str:
        """Get blockchain explorer URL."""
        return self.network_config["explorer"]
    
    @property
    def cost_estimate(self) -> str:
        """Get transaction cost estimate."""
        return self.network_config["cost_estimate"]
    
    def get_network_info(self) -> Dict:
        """Get full network configuration."""
        return self.network_config.copy()
    
    def __str__(self):
        """String representation of configuration."""
        return f"CDCConfig(network={self.network_name}, chain_id={self.chain_id}, diseases={len(self.addresses)})"
