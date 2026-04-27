#!/usr/bin/env python3
"""
Test script for custom provider functionality
Tests the GitHub URL parsing and Terraform generation
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from terraform_generator import TerraformGenerator

def test_custom_provider_parsing():
    """Test parsing of custom provider URLs"""
    print("=" * 60)
    print("Testing Custom Provider URL Parsing")
    print("=" * 60)
    
    # Test case 1: Valid Turbonomic provider URL
    print("\n1. Testing Turbonomic provider URL:")
    url1 = "https://github.com/IBM/terraform-provider-turbonomic"
    gen1 = TerraformGenerator(provider='other', custom_provider_url=url1)
    
    if gen1.custom_provider_config:
        print(f"   ✓ URL parsed successfully")
        print(f"   Provider name: {gen1.custom_provider_config['name']}")
        print(f"   Source: {gen1.custom_provider_config['source']}")
        print(f"   Version: {gen1.custom_provider_config['version']}")
        print(f"   Docs: {gen1.custom_provider_config['docs']}")
    else:
        print(f"   ✗ Failed to parse URL")
        return False
    
    # Test case 2: Valid custom provider URL
    print("\n2. Testing custom provider URL:")
    url2 = "https://github.com/hashicorp/terraform-provider-random"
    gen2 = TerraformGenerator(provider='other', custom_provider_url=url2)
    
    if gen2.custom_provider_config:
        print(f"   ✓ URL parsed successfully")
        print(f"   Provider name: {gen2.custom_provider_config['name']}")
        print(f"   Source: {gen2.custom_provider_config['source']}")
    else:
        print(f"   ✗ Failed to parse URL")
        return False
    
    # Test case 3: Invalid URL format
    print("\n3. Testing invalid URL format:")
    url3 = "https://github.com/IBM/not-a-provider"
    gen3 = TerraformGenerator(provider='other', custom_provider_url=url3)
    
    if gen3.custom_provider_config is None:
        print(f"   ✓ Correctly rejected invalid URL")
    else:
        print(f"   ✗ Should have rejected invalid URL")
        return False
    
    return True

def test_terraform_generation():
    """Test Terraform code generation with custom provider"""
    print("\n" + "=" * 60)
    print("Testing Terraform Code Generation with Custom Provider")
    print("=" * 60)
    
    url = "https://github.com/IBM/terraform-provider-turbonomic"
    gen = TerraformGenerator(provider='other', custom_provider_url=url)
    
    # Generate with empty components (just to test structure)
    components = []
    result = gen.generate_from_components(components)
    
    print("\n1. Generated files:")
    for filename in result.keys():
        print(f"   ✓ {filename}")
    
    print("\n2. main.tf content preview:")
    main_lines = result['main.tf'].split('\n')[:15]
    for line in main_lines:
        print(f"   {line}")
    
    print("\n3. providers.tf content:")
    provider_lines = result['providers.tf'].split('\n')
    for line in provider_lines:
        print(f"   {line}")
    
    print("\n4. variables.tf content preview:")
    var_lines = result['variables.tf'].split('\n')[:10]
    for line in var_lines:
        print(f"   {line}")
    
    return True

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("CUSTOM PROVIDER FUNCTIONALITY TEST SUITE")
    print("=" * 60)
    
    try:
        # Test URL parsing
        if not test_custom_provider_parsing():
            print("\n✗ URL parsing tests FAILED")
            return 1
        
        # Test Terraform generation
        if not test_terraform_generation():
            print("\n✗ Terraform generation tests FAILED")
            return 1
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        return 0
        
    except Exception as e:
        print(f"\n✗ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())

# Made with Bob
