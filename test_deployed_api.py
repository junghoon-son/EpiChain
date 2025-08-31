#!/usr/bin/env python3
"""
Test script for deployed EpiChain API service.
"""

import requests
import json
import sys

def test_deployed_api(base_url, api_key=None):
    """Test the deployed API service."""
    
    print(f"🧪 Testing deployed EpiChain API at: {base_url}")
    print("=" * 60)
    
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
        print(f"🔐 Using API key authentication")
    
    # Test 1: Health check
    print("\n1️⃣ Testing health check...")
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed")
            print(f"   Status: {data.get('status')}")
            print(f"   Network: {data.get('network')}")
            print(f"   Wallet: {data.get('wallet', 'N/A')[:10]}...")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test 2: Get CDC addresses
    print("\n2️⃣ Testing CDC addresses endpoint...")
    try:
        response = requests.get(f"{base_url}/api/addresses", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ CDC addresses retrieved")
            print(f"   Networks: {data.get('network')}")
            print(f"   Address count: {len(data.get('addresses', {}))}")
        else:
            print(f"❌ CDC addresses failed: {response.status_code}")
    except Exception as e:
        print(f"❌ CDC addresses error: {e}")
    
    # Test 3: Get wallet info
    print("\n3️⃣ Testing wallet info endpoint...")
    try:
        response = requests.get(f"{base_url}/api/wallet", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Wallet info retrieved")
            print(f"   Address: {data.get('address', 'N/A')[:10]}...")
            print(f"   Balance: {data.get('balance', 'N/A')} {data.get('currency', '')}")
        else:
            print(f"❌ Wallet info failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Wallet info error: {e}")
    
    # Test 4: Send COVID report
    print("\n4️⃣ Testing COVID report submission...")
    
    test_report = {
        "disease_type": "covid_positive",
        "loinc_code": "94500-6",
        "result_value": "Detected",
        "test_name": "SARS-CoV-2 RNA Test",
        "lab_id": "test_lab_deployed",
        "patient_id": "patient_test_123"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/report",
            json=test_report,
            headers=headers,
            timeout=30  # Blockchain transactions can take time
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ COVID report submitted successfully!")
            print(f"   Transaction: {data.get('transaction_hash', 'N/A')[:10]}...")
            print(f"   Disease: {data.get('disease_type')}")
            print(f"   Network: {data.get('network')}")
            print(f"   Explorer: {data.get('explorer_url', 'N/A')[:50]}...")
            
            # Verify transaction hash format
            tx_hash = data.get('transaction_hash', '')
            if tx_hash.startswith('0x') and len(tx_hash) == 66:
                print(f"✅ Transaction hash format is valid")
            else:
                print(f"⚠️ Transaction hash format may be invalid: {tx_hash}")
                
        else:
            print(f"❌ COVID report failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ COVID report error: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("🎯 API deployment test completed successfully!")
    print("\n💡 Next steps:")
    print("1. Update Canvas protocol EPICHAIN_API_URL with your deployed URL")
    print("2. Deploy the Canvas protocol")
    print("3. Test with real lab reports in Canvas")
    
    return True

def main():
    """Main test function."""
    if len(sys.argv) < 2:
        print("Usage: python test_deployed_api.py <API_URL> [API_KEY]")
        print("Example: python test_deployed_api.py https://abc123.ngrok.io")
        print("Example: python test_deployed_api.py https://epichain-api.herokuapp.com your-api-key")
        sys.exit(1)
    
    base_url = sys.argv[1].rstrip('/')
    api_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = test_deployed_api(base_url, api_key)
    
    if not success:
        print("\n❌ Some tests failed. Check the API service logs.")
        sys.exit(1)

if __name__ == '__main__':
    main()
