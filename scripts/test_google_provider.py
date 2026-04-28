#!/usr/bin/env python3
"""
Test script for Google Cloud provider configuration
Tests that Google provider generates correct configuration without IBM resources
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from terraform_generator import TerraformGenerator

def test_google_provider():
    """Test Google Cloud provider configuration"""
    print("Testing Google Cloud Provider...")
    print("=" * 60)
    
    # Create generator with Google provider
    gen = TerraformGenerator(provider='google')
    
    # Create test components (IBM shapes from diagram)
    components = [
        {
            'id': '1',
            'name': 'IBM Cloud',
            'type': 'ibm_resource_group',
            'shape': 'mxgraph.ibm_cloud.ibm-cloud',
            'service': None
        },
        {
            'id': '2',
            'name': 'VPC',
            'type': 'ibm_is_vpc',
            'shape': 'mxgraph.ibm_cloud.ibm-cloud--vpc',
            'service': None
        }
    ]
    
    # Generate Terraform files
    files = gen.generate_from_components(components)
    
    print("\n✅ Generated Files:")
    print("-" * 60)
    
    # Check main.tf
    print("\n📄 main.tf:")
    print("-" * 60)
    print(files['main.tf'])
    
    # Check variables.tf
    print("\n📄 variables.tf:")
    print("-" * 60)
    print(files['variables.tf'])
    
    # Check providers.tf
    print("\n📄 providers.tf:")
    print("-" * 60)
    print(files['providers.tf'])
    
    # Verify no IBM resources in main.tf
    main_tf = files['main.tf']
    
    print("\n" + "=" * 60)
    
    # Check for IBM resources (should NOT be present)
    if 'ibm_resource_group' in main_tf:
        print("❌ ERROR: Found ibm_resource_group in main.tf (should not be present for Google provider)")
        return False
    else:
        print("✅ No ibm_resource_group found in main.tf")
    
    if 'ibm_is_vpc' in main_tf:
        print("❌ ERROR: Found ibm_is_vpc in main.tf (should not be present for Google provider)")
        return False
    else:
        print("✅ No ibm_is_vpc found in main.tf")
    
    if 'ibm_resource_instance' in main_tf:
        print("❌ ERROR: Found ibm_resource_instance in main.tf (should not be present for Google provider)")
        return False
    else:
        print("✅ No ibm_resource_instance found in main.tf")
    
    # Check for Google provider configuration
    if 'provider "google"' in files['providers.tf']:
        print("✅ Google provider configuration found!")
    else:
        print("❌ ERROR: Google provider configuration not found")
        return False
    
    # Check for Google variables
    if 'project_id' in files['variables.tf']:
        print("✅ Google project_id variable found!")
    else:
        print("❌ ERROR: Google project_id variable not found")
        return False
    
    # Check for Google required provider
    if 'hashicorp/google' in main_tf:
        print("✅ Google required provider found!")
    else:
        print("❌ ERROR: Google required provider not found")
        return False
    
    print("\n" + "=" * 60)
    print("✅ All Google Cloud provider tests passed!")
    return True

if __name__ == '__main__':
    success = test_google_provider()
    sys.exit(0 if success else 1)

# Made with Bob
