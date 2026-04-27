#!/usr/bin/env python3
"""
Test script to verify Terraform Cloud provider generation
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from terraform_generator import TerraformGenerator

def test_terraform_provider():
    """Test Terraform Cloud provider configuration"""
    print("Testing Terraform Cloud Provider...")
    print("=" * 60)
    
    # Create generator with terraform provider
    generator = TerraformGenerator(provider='terraform')
    
    # Test with sample components
    components = [
        {
            'type': 'ibm_is_vpc',
            'name': 'test-vpc',
            'service': None
        }
    ]
    
    # Generate Terraform files
    files = generator.generate_from_components(components)
    
    # Display results
    print("\n✅ Generated Files:")
    print("-" * 60)
    
    for filename, content in files.items():
        print(f"\n📄 {filename}:")
        print("-" * 60)
        print(content)
        print()
    
    # Verify provider configuration
    if 'provider "tfe"' in files['providers.tf']:
        print("✅ Terraform Cloud provider configuration found!")
    else:
        print("❌ Terraform Cloud provider configuration NOT found!")
        return False
    
    # Verify variables
    if 'tfe_token' in files['variables.tf']:
        print("✅ Terraform Cloud variables found!")
    else:
        print("❌ Terraform Cloud variables NOT found!")
        return False
    
    # Verify required provider
    if 'hashicorp/tfe' in files['main.tf']:
        print("✅ Terraform Cloud required provider found!")
    else:
        print("❌ Terraform Cloud required provider NOT found!")
        return False
    
    print("\n" + "=" * 60)
    print("✅ All Terraform Cloud provider tests passed!")
    return True

if __name__ == '__main__':
    success = test_terraform_provider()
    sys.exit(0 if success else 1)

# Made with Bob
