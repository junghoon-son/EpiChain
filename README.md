# EpiChain 🔗🏥

**Blockchain-based Disease Reporting System**

A decentralized system enabling healthcare labs to report disease data to CDC addresses using blockchain transactions as immutable counters. Each positive test result sends a small ETH transaction to a CDC-controlled address, creating a transparent, real-time disease surveillance system.

## 🎯 Concept

Instead of traditional centralized reporting systems, labs send tiny blockchain transactions to CDC addresses:
- **COVID positive test** → sends 0.0001 ETH to `CDC_COVID_ADDRESS`
- **A1C > 8** → sends 0.0001 ETH to `CDC_A1C_ADDRESS`  
- **Flu positive** → sends 0.0001 ETH to `CDC_FLU_ADDRESS`

The CDC can monitor these addresses to get real-time disease counts from the blockchain balance.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Using uv (recommended)
uv sync && uv add web3 eth-account python-dotenv click requests colorama setuptools

# Or using pip
pip install -r requirements.txt
```

### 2. Choose Your Network

**🏆 Recommended: Polygon Amoy (Testnet)**
- **Cost**: FREE testnet tokens
- **Speed**: 2-3 second confirmations
- **Perfect for**: Development & testing
- **Currency**: POL (latest Polygon testnet)

```bash
# Create wallet on cheap Polygon network (default)
uv run python cli.py --network polygon_amoy create-wallet

# Get free testnet POL
uv run python cli.py --network polygon_amoy request-funds --address YOUR_ADDRESS

# Send your first report (practically free!)
uv run python cli.py --network polygon_amoy report covid_positive --wait

# View CDC dashboard
uv run python cli.py --network polygon_amoy dashboard
```

**💰 Production: Polygon Mainnet**
- **Cost**: ~$0.01 per report (99.9% cheaper than Ethereum!)
- **Speed**: 2-3 second confirmations

```bash
uv run python cli.py --network polygon_mainnet create-wallet
# Buy MATIC and send to your wallet
uv run python cli.py --network polygon_mainnet report covid_positive
```

**⚡ Alternative Networks**
```bash
# View all available networks
uv run python cli.py networks

# Ethereum Sepolia (expensive but compatible)
uv run python cli.py --network ethereum_sepolia create-wallet

# BSC Testnet (alternative cheap option)
uv run python cli.py --network bsc_testnet create-wallet
```

## 📋 CLI Commands

### Wallet Management
```bash
# Create new wallet
python cli.py create-wallet

# Check wallet info
python cli.py wallet-info

# Request testnet funds
python cli.py request-funds --address YOUR_ADDRESS
```

### Disease Reporting
```bash
# Send disease report
python cli.py report covid_positive --value 0.0001

# List available disease types
python cli.py list-diseases

# View CDC dashboard
python cli.py dashboard
```

## 🧬 Lab Integration

### Using the Decorator

The easiest way to integrate EpiChain into your lab systems is using the `@report_decorator`:

```python
from epichain.reporter import report_decorator
from epichain import CDCConfig

config = CDCConfig()

@report_decorator('covid_positive', cdc_config=config)
def process_covid_test(sample_id):
    # Your existing test processing logic
    result = run_covid_analysis(sample_id)
    return result  # 'positive' automatically triggers CDC report

@report_decorator('a1c_high', cdc_config=config)
def process_a1c_test(sample_id, a1c_value):
    if a1c_value > 8.0:
        return 'high'  # Triggers CDC report
    return 'normal'
```

### Manual Reporting

```python
from epichain import LabWallet, DiseaseReporter, CDCConfig

# Initialize
wallet = LabWallet.from_private_key(os.getenv('LAB_PRIVATE_KEY'))
config = CDCConfig()
reporter = DiseaseReporter(wallet, config)

# Send report
tx_hash = reporter.send_report('covid_positive', value_eth=0.0001)
print(f"Reported to CDC: {tx_hash}")
```

## 🏥 Example Lab Integration

Run the example lab simulation:

```bash
python examples/lab_integration_example.py
```

This simulates a lab processing COVID, A1C, and Flu tests with automatic CDC reporting.

## 🌐 Network Configuration

Currently configured for **Sepolia Testnet**:
- Chain ID: 11155111
- RPC: Infura Sepolia endpoint
- Faucets: Various Sepolia faucets available

### CDC Addresses (Testnet)

```
covid_positive:  0x742d35Cc6634C0532925a3b8D77f4A4e6123c7a3
a1c_high:        0x9cb2f220552bD432803012645Hac189451c2a2b4
flu_positive:    0xacb3f330663cD542914023456Hac189451c2a2c5
```

## 🔧 Architecture

### Components

1. **LabWallet** - Manages lab's private keys and ETH transactions
2. **CDCConfig** - Manages CDC addresses for different disease types
3. **DiseaseReporter** - Handles sending reports to CDC addresses
4. **CLI** - Command-line interface for lab operations
5. **Decorator** - Easy integration for existing lab functions

### Transaction Flow

```
Lab Test Result → Decorator/Reporter → Blockchain Transaction → CDC Address
```

### Data Privacy

- Only transaction metadata is on-chain (no patient data)
- Lab identity is pseudonymous (wallet address only)
- CDC gets aggregate counts, not individual patient records

## 🛡️ Security Considerations

- **Private Keys**: Store securely, never commit to version control
- **Testnet Only**: This implementation is for Sepolia testnet
- **Production**: Would need additional security, key management, monitoring
- **Compliance**: Ensure HIPAA/healthcare regulation compliance

## 🔮 Future Enhancements

- **ERC-20 Tokens**: Custom tokens instead of ETH for better economics
- **Smart Contracts**: More sophisticated reporting logic
- **Dashboard**: Web-based CDC monitoring dashboard  
- **Encryption**: Encrypted metadata in transaction data
- **Multi-sig**: Multi-signature wallets for lab security
- **Mainnet**: Production deployment considerations

## 📊 Monitoring

### Check CDC Reports
```bash
# View all disease reports
python cli.py dashboard

# Check specific disease
python cli.py dashboard covid_positive
```

### Blockchain Explorers
View transactions on [Sepolia Etherscan](https://sepolia.etherscan.io/)

## 🤝 Contributing

This is a proof-of-concept for blockchain-based disease reporting. Contributions welcome for:

- Additional disease types
- Enhanced security features
- Production deployment guides
- Integration with existing lab systems

## ⚖️ License

MIT License - See LICENSE file for details.

---

**Disclaimer**: This is a proof-of-concept for educational purposes. Production healthcare systems require additional security, compliance, and regulatory considerations.
