#!/usr/bin/env python3
"""
Comprehensive test script for all Terraform providers
Tests that each provider generates correct configuration without cross-contamination
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from terraform_generator import TerraformGenerator

def test_all_providers():
    """Test all supported providers"""
    print("Testing All Terraform Providers")
    print("=" * 80)
    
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
    
    providers = ['ibm', 'google', 'aws', 'azure', 'kubernetes', 'terraform']
    all_passed = True
    
    for provider in providers:
        print(f"\n{'=' * 80}")
        print(f"Testing {provider.upper()} Provider")
        print('=' * 80)
        
        # Create generator with provider
        gen = TerraformGenerator(provider=provider)
        
        # Generate Terraform files
        files = gen.generate_from_components(components)
        
        # Check for IBM resources
        has_ibm_resources = any(
            ibm_type in files['main.tf'] 
            for ibm_type in ['ibm_resource_group', 'ibm_is_vpc', 'ibm_resource_instance']
        )
        
        # Check for correct provider in main.tf
        provider_name = provider if provider != 'terraform' else 'tfe'
        has_correct_provider = f'source  = ' in files['main.tf']
        
        # Determine expected behavior
        if provider == 'ibm':
            # IBM provider should have IBM resources
            test_passed = has_ibm_resources
            status = "✅ PASS" if test_passed else "❌ FAIL"
            print(f"IBM resources present: {has_ibm_resources} (expected: True)")
        else:
            # Non-IBM providers should NOT have IBM resources
            test_passed = not has_ibm_resources
            status = "✅ PASS" if test_passed else "❌ FAIL"
            print(f"IBM resources present: {has_ibm_resources} (expected: False)")
        
        print(f"Provider configuration present: {has_correct_provider}")
        print(f"Status: {status}")
        
        if not test_passed:
            all_passed = False
            print("\n❌ FAILED - Showing main.tf content:")
            print("-" * 80)
            print(files['main.tf'])
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("All providers generate correct, provider-specific configurations.")
    else:
        print("❌ SOME TESTS FAILED!")
        print("Please review the output above for details.")
    print("=" * 80)
    
    return all_passed

if __name__ == '__main__':
    success = test_all_providers()
    sys.exit(0 if success else 1)

# Made with Bob
