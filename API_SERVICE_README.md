# 🔬 EpiChain Canvas Integration via API Service

This solution works around Canvas's import restrictions by using an external API service to handle blockchain transactions.

## 🏗️ Architecture

```
Canvas Lab Report → COVID Protocol → HTTP API → EpiChain Service → Blockchain
```

1. **Canvas Protocol** detects COVID results and sends HTTP requests
2. **EpiChain API Service** receives requests and sends blockchain transactions
3. **Monitor Dashboard** shows live transactions (optional)

## 🚀 Quick Start

### 1. Start the API Service

```bash
# Option 1: Use startup script
./start_api_service.sh

# Option 2: Manual start
source venv/bin/activate
python epichain_api_service.py
```

The service will start on `http://localhost:8000`

### 2. Deploy Canvas Protocol

1. Update `EPICHAIN_API_URL` in `covid_protocol.py` if needed
2. Deploy the protocol to Canvas
3. The protocol will automatically send HTTP requests when COVID results are detected

### 3. Test the Integration

```bash
# Test the API service
python test_api_service.py

# Monitor transactions (optional)
./venv/bin/python start_monitor.py
```

## 📡 API Endpoints

### Health Check
```bash
GET /health
```

### Submit COVID Report
```bash
POST /api/report
Content-Type: application/json

{
  "disease_type": "covid_positive",
  "loinc_code": "94500-6",
  "result_value": "Detected",
  "test_name": "SARS-CoV-2 RNA Test",
  "lab_id": "canvas_lab",
  "patient_id": "patient_123"
}
```

### Get CDC Addresses
```bash
GET /api/addresses
```

### Get Wallet Info
```bash
GET /api/wallet
```

## 🔧 Configuration

### Environment Variables

```bash
# Required for production
LAB_PRIVATE_KEY=0x1234567890abcdef...

# Optional (uses defaults)
NETWORK=polygon_amoy
RPC_URL=https://rpc-amoy.polygon.technology/
```

### Canvas Protocol Configuration

In `covid_protocol.py`, update the API URL:

```python
EPICHAIN_API_URL = "http://your-server:8000/api/report"
```

## 🎯 How It Works

### 1. Canvas Protocol Detection

The Canvas protocol (`covid_protocol.py`) monitors for:
- **LOINC Codes**: `94500-6`, `94531-1`, `94558-4` (COVID-19 tests)
- **Result Values**: "Detected", "Positive" → `covid_positive`
- **Result Values**: "Not Detected", "Negative" → `covid_negative`

### 2. HTTP Effect Generation

When COVID is detected, the protocol creates an HTTP Effect:

```python
effect = Effect(
    type="http_request",
    data={
        "url": EPICHAIN_API_URL,
        "method": "POST",
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(report_data)
    }
)
```

### 3. API Service Processing

The API service:
1. Receives the HTTP request
2. Validates the COVID report data
3. Creates blockchain transaction with encoded test data
4. Sends transaction to appropriate CDC address
5. Returns transaction hash and explorer link

### 4. Blockchain Transaction

Each transaction includes:
- **To**: CDC address (`covid_positive` or `covid_negative`)
- **Value**: 0.0001 ETH (represents the report)
- **Data**: Encoded test information (LOINC, result, lab, patient)

## 🔍 Monitoring

### Live Dashboard

Start the monitor to see transactions in real-time:

```bash
./venv/bin/python start_monitor.py
```

Visit `http://localhost:5550` to see:
- Live transaction feed with animations
- 24-hour sparkline charts
- Categorized CDC addresses
- Real-time statistics

### Transaction Explorer

All transactions are viewable on the blockchain explorer:
- **Polygon Amoy**: https://amoy.polygonscan.com

## 🧪 Testing

### Test COVID Reports

```bash
# Test positive result
curl -X POST http://localhost:8000/api/report \
  -H "Content-Type: application/json" \
  -d '{
    "disease_type": "covid_positive",
    "loinc_code": "94500-6",
    "result_value": "Detected",
    "test_name": "SARS-CoV-2 RNA Test",
    "lab_id": "test_lab",
    "patient_id": "patient_123"
  }'
```

### Test Canvas Protocol

Create a mock lab report in Canvas with:
- **LOINC Code**: `94500-6`
- **Result Value**: `"Detected"` or `"Not Detected"`

## 🔐 Security Considerations

### Production Deployment

1. **Secure the API**: Add authentication/authorization
2. **HTTPS**: Use SSL/TLS for API communication
3. **Wallet Security**: Use secure key management
4. **Rate Limiting**: Prevent API abuse
5. **Monitoring**: Log all transactions and API calls

### Network Configuration

- **Testnet**: Use Polygon Amoy for testing
- **Mainnet**: Switch to Polygon mainnet for production
- **Gas Management**: Monitor gas prices and wallet balance

## 🚨 Troubleshooting

### API Service Issues

```bash
# Check if service is running
curl http://localhost:8000/health

# Check wallet balance
curl http://localhost:8000/api/wallet

# View service logs
python epichain_api_service.py
```

### Canvas Protocol Issues

1. Check Canvas logs for HTTP request errors
2. Verify `EPICHAIN_API_URL` is correct
3. Ensure API service is accessible from Canvas

### Blockchain Issues

1. Check wallet has sufficient balance
2. Verify RPC endpoint is working
3. Check gas prices and network congestion

## 📈 Scaling

### Multiple Labs

Each lab can:
1. Run their own API service with unique wallet
2. Use shared API service with lab identification
3. Configure different CDC addresses per lab

### High Volume

For high transaction volumes:
1. Use transaction batching
2. Implement queue system
3. Use multiple wallets for parallel processing
4. Consider Layer 2 solutions

## 🔗 Integration Examples

### Canvas Protocol Deployment

```python
# In Canvas, the protocol automatically:
# 1. Detects COVID results
# 2. Sends HTTP requests to API service
# 3. API service handles blockchain transactions
```

### Custom Lab Integration

```python
# Direct API integration for custom labs
import requests

report = {
    "disease_type": "covid_positive",
    "loinc_code": "94500-6",
    "result_value": "Detected",
    "test_name": "SARS-CoV-2 RNA Test",
    "lab_id": "my_lab",
    "patient_id": "patient_456"
}

response = requests.post(
    "http://localhost:8000/api/report",
    json=report
)
```

This API-based approach provides a clean separation between Canvas restrictions and blockchain functionality while maintaining real-time COVID reporting capabilities!
