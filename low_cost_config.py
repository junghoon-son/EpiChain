#!/usr/bin/env python3
"""
Ultra-Low Cost Transaction Configuration for EpiChain
Optimized for minimal gas fees on Polygon Amoy testnet.
"""

class LowCostConfig:
    """Configuration for ultra-low cost transactions."""
    
    # Ultra-minimal gas settings
    MIN_GAS_PRICE_GWEI = 1.0  # 1 gwei minimum
    GAS_PRICE_BUFFER = 1.01   # Only 1% buffer
    GAS_LIMIT_BUFFER = 1.02   # Only 2% buffer
    
    # Minimal transaction values
    MIN_TRANSACTION_VALUE = 0.000001  # 1 microETH (0.000001 ETH)
    
    # Fallback gas limits (ultra-conservative)
    FALLBACK_GAS_LIMIT_WITH_DATA = 23000    # Reduced from 25000
    FALLBACK_GAS_LIMIT_SIMPLE = 21000       # Standard ETH transfer
    
    # Network-specific optimizations for Polygon Amoy
    POLYGON_AMOY_OPTIMIZATIONS = {
        "max_priority_fee_per_gas": 1,  # 1 wei priority fee
        "max_fee_per_gas": 2000000000,  # 2 gwei max fee
        "use_eip1559": True,            # Use EIP-1559 for better fee estimation
    }
    
    @classmethod
    def get_optimized_gas_params(cls, current_gas_price: int, is_urgent: bool = False) -> dict:
        """Get optimized gas parameters for minimal cost."""
        from web3 import Web3
        
        # Calculate ultra-low gas price
        min_gas_price = Web3.to_wei(cls.MIN_GAS_PRICE_GWEI, 'gwei')
        
        if is_urgent:
            # If urgent, use small buffer but still very low
            gas_price = max(int(current_gas_price * 1.05), min_gas_price)
        else:
            # For non-urgent, use minimal buffer
            gas_price = max(int(current_gas_price * cls.GAS_PRICE_BUFFER), min_gas_price)
        
        return {
            'gasPrice': gas_price,
            'min_gas_price_gwei': Web3.from_wei(min_gas_price, 'gwei'),
            'actual_gas_price_gwei': Web3.from_wei(gas_price, 'gwei'),
            'cost_optimization': 'ultra_low'
        }
    
    @classmethod
    def calculate_minimal_cost(cls, gas_limit: int, gas_price: int, value_eth: float = None) -> dict:
        """Calculate the absolute minimal transaction cost."""
        from web3 import Web3
        
        if value_eth is None:
            value_eth = cls.MIN_TRANSACTION_VALUE
        
        gas_cost_wei = gas_limit * gas_price
        value_wei = Web3.to_wei(value_eth, 'ether')
        total_cost_wei = gas_cost_wei + value_wei
        
        return {
            'gas_cost_eth': Web3.from_wei(gas_cost_wei, 'ether'),
            'value_eth': value_eth,
            'total_cost_eth': Web3.from_wei(total_cost_wei, 'ether'),
            'gas_limit': gas_limit,
            'gas_price_gwei': Web3.from_wei(gas_price, 'gwei'),
            'optimization_level': 'maximum'
        }
    
    @classmethod
    def print_cost_summary(cls, cost_info: dict):
        """Print a formatted cost summary."""
        print("\n💰 Ultra-Low Cost Transaction Summary:")
        print(f"   Gas Cost: {cost_info['gas_cost_eth']:.8f} ETH")
        print(f"   Value: {cost_info['value_eth']:.8f} ETH") 
        print(f"   Total Cost: {cost_info['total_cost_eth']:.8f} ETH")
        print(f"   Gas Price: {cost_info['gas_price_gwei']:.2f} gwei")
        print(f"   Gas Limit: {cost_info['gas_limit']:,}")
        print(f"   Optimization: {cost_info['optimization_level']}")
        print("   ⚡ Optimized for minimum cost (may be slower)")
