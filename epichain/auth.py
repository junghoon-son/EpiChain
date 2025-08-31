"""
Authentication module for Canvas Medical API.
"""

import os
import sys
import requests
from typing import Optional, Dict
from dotenv import load_dotenv


class CanvasAuth:
    """Handles authentication with Canvas Medical API."""
    
    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        """
        Initialize Canvas authentication.
        
        Args:
            client_id: Canvas client ID (defaults to env var CANVAS_CLIENT_ID)
            client_secret: Canvas client secret (defaults to env var CANVAS_CLIENT_SECRET)
        """
        load_dotenv()
        
        self.client_id = client_id or os.getenv('CANVAS_CLIENT_ID')
        self.client_secret = client_secret or os.getenv('CANVAS_CLIENT_SECRET')
        self.base_url = 'https://xpc-dev.canvasmedical.com'
        self._bearer_token = None
        
        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Canvas credentials not found. Provide client_id and client_secret "
                "or set CANVAS_CLIENT_ID and CANVAS_CLIENT_SECRET environment variables."
            )
    
    def get_bearer_token(self) -> str:
        """
        Get bearer token from Canvas Medical API.
        
        Returns:
            Bearer token string
            
        Raises:
            requests.RequestException: If API request fails
            ValueError: If response is invalid
        """
        url = f'{self.base_url}/auth/token/'
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }
        
        try:
            response = requests.post(url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            
            if 'access_token' not in token_data:
                raise ValueError("No access_token in response")
            
            self._bearer_token = token_data['access_token']
            return self._bearer_token
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to get bearer token: {e}")
    
    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authorization headers with bearer token.
        
        Returns:
            Dictionary with Authorization header
        """
        if not self._bearer_token:
            self.get_bearer_token()
        
        return {
            'Authorization': f'Bearer {self._bearer_token}',
            'Content-Type': 'application/json'
        }
    
    def refresh_token(self) -> str:
        """
        Force refresh the bearer token.
        
        Returns:
            New bearer token string
        """
        self._bearer_token = None
        return self.get_bearer_token()


def get_canvas_bearer_token(client_id: Optional[str] = None, client_secret: Optional[str] = None) -> str:
    """
    Convenience function to get Canvas Medical bearer token.
    
    Args:
        client_id: Canvas client ID (optional, uses env var if not provided)
        client_secret: Canvas client secret (optional, uses env var if not provided)
    
    Returns:
        Bearer token string
    """
    auth = CanvasAuth(client_id, client_secret)
    return auth.get_bearer_token()


def get_canvas_auth_headers(client_id: Optional[str] = None, client_secret: Optional[str] = None) -> Dict[str, str]:
    """
    Convenience function to get Canvas Medical auth headers.
    
    Args:
        client_id: Canvas client ID (optional, uses env var if not provided)
        client_secret: Canvas client secret (optional, uses env var if not provided)
    
    Returns:
        Dictionary with Authorization header
    """
    auth = CanvasAuth(client_id, client_secret)
    return auth.get_auth_headers()


def main():
    """CLI entry point for getting Canvas Medical bearer token."""
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description='Get Canvas Medical API bearer token')
    parser.add_argument('--client-id', help='Canvas client ID (or set CANVAS_CLIENT_ID env var)')
    parser.add_argument('--client-secret', help='Canvas client secret (or set CANVAS_CLIENT_SECRET env var)')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    parser.add_argument('--headers', action='store_true', help='Output auth headers instead of just token')
    
    args = parser.parse_args()
    
    try:
        auth = CanvasAuth(args.client_id, args.client_secret)
        
        if args.headers:
            headers = auth.get_auth_headers()
            if args.json:
                print(json.dumps(headers, indent=2))
            else:
                for key, value in headers.items():
                    print(f"{key}: {value}")
        else:
            token = auth.get_bearer_token()
            if args.json:
                print(json.dumps({"access_token": token}))
            else:
                print(token)
                
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)


if __name__ == "__main__":
    main()
