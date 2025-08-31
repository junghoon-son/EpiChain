#!/usr/bin/env python3
"""
Quick test script to verify the API endpoint is working.
"""

import requests
import json

# Test the ngrok endpoint
API_URL = "https://5d94462c285b.ngrok-free.app"

def test_health():
    """Test the health endpoint."""
    try:
        print(f"🔍 Testing health endpoint: {API_URL}/health")
        response = requests.get(f"{API_URL}/health", timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed!")
            print(f"Service: {data.get('service')}")
            print(f"Network: {data.get('network')}")
            print(f"Wallet: {data.get('wallet', 'N/A')[:10]}...")
        else:
            print(f"❌ Health check failed: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_covid_report():
    """Test sending a COVID report."""
    try:
        print(f"\n🧪 Testing COVID report endpoint: {API_URL}/api/report")
        
        report_data = {
            "disease_type": "covid_positive",
            "loinc_code": "94500-6",
            "result_value": "Detected",
            "test_name": "SARS-CoV-2 RNA Test",
            "timestamp": "2025-08-30T22:00:00Z",
            "lab_id": "test_lab",
            "patient_id": "patient_123"
        }
        
        response = requests.post(
            f"{API_URL}/api/report",
            json=report_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ COVID report sent successfully!")
            print(f"Transaction: {data.get('transaction_hash', 'N/A')[:10]}...")
            print(f"Explorer: {data.get('explorer_url', 'N/A')[:50]}...")
        else:
            print(f"❌ COVID report failed: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ COVID report error: {e}")
        return False

def main():
    """Run endpoint tests."""
    print("🚀 Testing EpiChain API Endpoint")
    print("=" * 50)
    
    # Test health endpoint
    health_ok = test_health()
    
    if health_ok:
        # Test COVID report endpoint
        report_ok = test_covid_report()
        
        if report_ok:
            print(f"\n✅ All tests passed! Endpoint is working correctly.")
        else:
            print(f"\n⚠️ Health check passed but COVID report failed.")
    else:
        print(f"\n❌ Health check failed. API service may not be running.")
    
    print(f"\n💡 Canvas protocol should use: {API_URL}/api/report")

if __name__ == '__main__':
    main()
