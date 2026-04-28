#!/usr/bin/env python3
"""
Test script to verify Google provider generates only Google resources
"""
import requests
import json

def test_google_provider():
    """Test that Google provider doesn't generate IBM resources"""
    
    # Simulate a simple diagram with Google Cloud components
    test_data = {
        'components': [
            {
                'id': 'vpc1',
                'type': 'ibm_is_vpc',  # This should be ignored for Google
                'name': 'my-vpc',
                'properties': {}
            },
            {
                'id': 'subnet1',
                'type': 'ibm_is_subnet',  # This should be ignored for Google
                'name': 'my-subnet',
                'properties': {}
            }
        ],
        'provider': 'google'
    }
    
    print("Testing Google provider with IBM component types...")
    print(f"Provider: {test_data['provider']}")
    print(f"Components: {len(test_data['components'])}")
    
    try:
        response = requests.post(
            'http://localhost:5002/api/generate',
            json=test_data,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            main_tf = result['files'].get('main.tf', '')
            
            print("\n✅ Request successful!")
            print("\n" + "="*60)
            print("Generated main.tf:")
            print("="*60)
            print(main_tf)
            print("="*60)
            
            # Check for IBM resources (should NOT be present)
            if 'ibm_' in main_tf.lower():
                print("\n❌ FAIL: Found IBM resources in Google provider output!")
                print("   This is the bug we're trying to fix.")
                return False
            else:
                print("\n✅ PASS: No IBM resources found in Google provider output!")
                print("   The bug is fixed!")
                return True
        else:
            print(f"\n❌ Request failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == '__main__':
    success = test_google_provider()
    exit(0 if success else 1)

# Made with Bob
