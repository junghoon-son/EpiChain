"""
Disease reporting functionality for sending transactions to CDC addresses.
"""

import sys
import os
from typing import Dict, Any
from .wallet import LabWallet
from .config import CDCConfig

# Add the project root to Python path for low cost config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from low_cost_config import LowCostConfig
except ImportError:
    LowCostConfig = None  # Fallback if config not available


class DiseaseReporter:
    """Handles disease reporting transactions to CDC addresses."""
    
    def __init__(self, lab_wallet: LabWallet, cdc_config: CDCConfig):
        """Initialize disease reporter with lab wallet and CDC config."""
        self.lab_wallet = lab_wallet
        self.cdc_config = cdc_config
        self.w3 = lab_wallet.w3
        
    def send_report(self, disease_type: str, value_eth: float = 0.0001, data: str = "") -> str:
        """
        Send a disease report transaction to the appropriate CDC address.
        
        Args:
            disease_type: Type of disease (e.g., 'covid_positive', 'a1c_high')
            value_eth: Amount of ETH to send (represents the "token" count)
            data: Optional hex data to include in transaction
            
        Returns:
            Transaction hash
        """
        if not self.lab_wallet.account:
            raise ValueError("No lab wallet account loaded")
        
        # Get CDC address for this disease type
        cdc_address = self.cdc_config.get_address(disease_type)
        
        # Get current gas price with ultra-low cost optimization
        try:
            current_gas_price = self.w3.eth.gas_price
            print(f"🔍 Current gas price: {current_gas_price} wei ({self.w3.from_wei(current_gas_price, 'gwei')} gwei)")
            
            # Use low cost configuration if available
            if LowCostConfig:
                gas_params = LowCostConfig.get_optimized_gas_params(current_gas_price, is_urgent=False)
                gas_price = gas_params['gasPrice']
                print(f"💰 Ultra-low optimized gas price: {gas_params['actual_gas_price_gwei']:.2f} gwei")
            else:
                # Fallback to manual optimization
                gas_price = int(float(current_gas_price) * 1.01)  # Only 1% buffer
                min_gas_price = self.w3.to_wei('1', 'gwei')
                gas_price = max(gas_price, min_gas_price)
                print(f"💰 Manual ultra-low gas price: {self.w3.from_wei(gas_price, 'gwei')} gwei")
                
        except (ConnectionError, TimeoutError, ValueError) as e:
            print(f"⚠️  Using fallback gas price due to: {e}")
            gas_price = self.w3.to_wei('1', 'gwei')  # Ultra-low 1 gwei fallback
        
        # Get nonce including pending transactions to avoid "nonce too low" errors
        nonce = self.w3.eth.get_transaction_count(self.lab_wallet.address, 'pending')
        
        # Build initial transaction for gas estimation
        transaction = {
            'to': cdc_address,
            'value': self.w3.to_wei(value_eth, 'ether'),
            'from': self.lab_wallet.address,
            'gasPrice': gas_price,
            'nonce': nonce,
            'chainId': self.cdc_config.chain_id,
        }
        
        # Add data if provided
        if data:
            transaction['data'] = data if data.startswith('0x') else f"0x{data}"
        
        # Estimate gas dynamically with minimal overhead
        try:
            gas_estimate = self.w3.eth.estimate_gas(transaction)
            # Use minimal buffer for ultra-low cost
            gas_limit = int(gas_estimate * 1.02)  # Only 2% buffer instead of 10%
            print(f"💰 Gas estimate: {gas_estimate}, ultra-low limit: {gas_limit}")
        except (ConnectionError, ValueError) as e:
            print(f"⚠️  Gas estimation failed: {e}")
            # Use minimal fallback gas limits
            gas_limit = 23000 if data else 21000  # Reduced from 25000 to 23000
            print(f"💰 Using minimal fallback gas limit: {gas_limit}")
        
        transaction['gas'] = gas_limit
        
        # Check if wallet has sufficient balance
        current_balance = self.w3.eth.get_balance(self.lab_wallet.address)
        total_cost = (gas_limit * gas_price) + self.w3.to_wei(value_eth, 'ether')
        
        currency = self.cdc_config.currency
        print(f"💰 Wallet balance: {self.w3.from_wei(current_balance, 'ether'):.6f} {currency}")
        print(f"💸 Transaction cost: {self.w3.from_wei(total_cost, 'ether'):.6f} {currency}")
        
        if current_balance < total_cost:
            shortage = self.w3.from_wei(total_cost - current_balance, 'ether')
            raise ValueError(f"Insufficient funds: need {shortage:.6f} more {currency} (balance: {self.w3.from_wei(current_balance, 'ether'):.6f}, cost: {self.w3.from_wei(total_cost, 'ether'):.6f})")
        
        # Sign transaction
        signed_txn = self.w3.eth.account.sign_transaction(transaction, self.lab_wallet.private_key)
        
        # Send transaction
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        tx_hash_hex = tx_hash.hex()
        
        print(f"✅ Ultra-low cost transaction submitted: {tx_hash_hex}")
        
        # Print cost summary using low cost config
        if LowCostConfig:
            cost_info = LowCostConfig.calculate_minimal_cost(
                gas_limit, gas_price, value_eth
            )
            LowCostConfig.print_cost_summary(cost_info)
        else:
            total_cost = self.w3.from_wei((gas_limit * gas_price) + self.w3.to_wei(value_eth, 'ether'), 'ether')
            print(f"💰 Total transaction cost: {total_cost:.8f} ETH")
        
        return tx_hash_hex
    
    def get_transaction_receipt(self, tx_hash: str, timeout: int = 120) -> Dict[str, Any]:
        """Wait for transaction to be mined and return receipt."""
        return self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
    
    def estimate_gas_cost(self, disease_type: str, data: str = "") -> Dict[str, float]:
        """Estimate gas cost for a disease report transaction."""
        cdc_address = self.cdc_config.get_address(disease_type)
        
        transaction = {
            'to': cdc_address,
            'value': self.w3.to_wei(0.0001, 'ether'),
            'from': self.lab_wallet.address,
        }
        
        if data:
            transaction['data'] = data if data.startswith('0x') else f"0x{data}"
        
        # Estimate gas
        try:
            gas_estimate = self.w3.eth.estimate_gas(transaction)
            # Add buffer to gas estimate
            gas_limit = int(gas_estimate * 1.1)
        except (ConnectionError, ValueError):
            # Fallback gas estimate if estimation fails
            gas_limit = 25000 if data else 21000
            gas_estimate = gas_limit
        
        # Get current gas price with ultra-minimal buffer
        try:
            current_gas_price = self.w3.eth.gas_price
            gas_price = int(float(current_gas_price) * 1.01)  # Ultra-minimal 1% buffer
            # Ensure minimum viable gas price
            min_gas_price = self.w3.to_wei('1', 'gwei')
            gas_price = max(gas_price, min_gas_price)
        except (ConnectionError, TimeoutError, ValueError):
            gas_price = self.w3.to_wei('1', 'gwei')  # Ultra-low fallback
        
        cost_wei = int(gas_limit) * int(gas_price)
        cost_eth = self.w3.from_wei(cost_wei, 'ether')
        
        return {
            'gas_estimate': gas_estimate,
            'gas_limit': gas_limit,
            'gas_price_gwei': self.w3.from_wei(gas_price, 'gwei'),
            'cost_eth': cost_eth,
            'cost_usd': float(cost_eth) * 0.7  # Rough MATIC/POL price estimate - ensure float conversion
        }
    
    def check_cdc_balance(self, disease_type: str) -> float:
        """Check how many reports (ETH balance) a CDC address has received."""
        cdc_address = self.cdc_config.get_address(disease_type)
        balance_wei = self.w3.eth.get_balance(cdc_address)
        return self.w3.from_wei(balance_wei, 'ether')
    
    def get_report_count(self, disease_type: str, report_value: float = 0.0001) -> int:
        """
        Estimate number of reports based on CDC address balance.
        Assumes each report sends the same ETH amount.
        """
        total_balance = self.check_cdc_balance(disease_type)
        return int(float(total_balance) / report_value)


def report_decorator(disease_type: str, cdc_config: CDCConfig = None, lab_wallet: LabWallet = None):
    """
    Decorator to automatically report disease results to CDC.
    
    Usage:
        @report_decorator('covid_positive')
        def process_covid_test(sample_id):
            # Your test processing logic
            return 'positive'  # or 'negative'
    """
    import os
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            # Only report if result indicates the disease condition
            if result and str(result).lower() in ['positive', 'high', 'abnormal', 'detected']:
                try:
                    # Use provided config or load from environment
                    config = cdc_config or CDCConfig()
                    wallet = lab_wallet or LabWallet.from_private_key(
                        os.getenv('LAB_PRIVATE_KEY'),
                        config.rpc_url
                    )
                    
                    reporter = DiseaseReporter(wallet, config)
                    tx_hash = reporter.send_report(disease_type)
                    
                    print(f"✅ Reported {disease_type} to CDC. TX: {tx_hash}")
                    
                except (ConnectionError, ValueError) as e:
                    print(f"❌ Failed to report {disease_type}: {e}")
            
            return result
        return wrapper
    return decorator
