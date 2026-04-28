#!/usr/bin/env python3
"""
Test multi-provider resource generation
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from terraform_generator import TerraformGenerator

def test_google_provider():
    """Test Google Cloud provider resource generation"""
    print("\n=== Testing Google Cloud Provider ===")
    
    generator = TerraformGenerator(provider='google')
    
    # Test components
    components = [
        {'type': 'vpc', 'name': 'test-network'},
        {'type': 'subnet', 'name': 'test-subnet'},
        {'type': 'compute_instance', 'name': 'test-vm'},
        {'type': 'resource_group', 'name': 'test-project'}
    ]
    
    result = generator.generate_from_components(components)
    
    # Verify main.tf
    assert 'google_compute_network' in result['main.tf'], "Google VPC resource not found"
    assert 'google_compute_subnetwork' in result['main.tf'], "Google subnet resource not found"
    assert 'google_compute_instance' in result['main.tf'], "Google compute instance not found"
    assert 'google_project' in result['main.tf'], "Google project not found"
    assert 'ibm_' not in result['main.tf'], "IBM resources should not appear in Google provider"
    
    print("✓ Google Cloud provider test passed")
    print(f"Generated {len(generator.resources)} resources")
    return True

def test_aws_provider():
    """Test AWS provider resource generation"""
    print("\n=== Testing AWS Provider ===")
    
    generator = TerraformGenerator(provider='aws')
    
    components = [
        {'type': 'vpc', 'name': 'test-vpc'},
        {'type': 'subnet', 'name': 'test-subnet'},
        {'type': 'compute_instance', 'name': 'test-ec2'},
        {'type': 'database', 'name': 'test-rds'}
    ]
    
    result = generator.generate_from_components(components)
    
    # Verify main.tf
    assert 'aws_vpc' in result['main.tf'], "AWS VPC resource not found"
    assert 'aws_subnet' in result['main.tf'], "AWS subnet resource not found"
    assert 'aws_instance' in result['main.tf'], "AWS EC2 instance not found"
    assert 'aws_db_instance' in result['main.tf'], "AWS RDS instance not found"
    assert 'ibm_' not in result['main.tf'], "IBM resources should not appear in AWS provider"
    
    print("✓ AWS provider test passed")
    print(f"Generated {len(generator.resources)} resources")
    return True

def test_azure_provider():
    """Test Azure provider resource generation"""
    print("\n=== Testing Azure Provider ===")
    
    generator = TerraformGenerator(provider='azure')
    
    components = [
        {'type': 'vpc', 'name': 'test-vnet'},
        {'type': 'subnet', 'name': 'test-subnet'},
        {'type': 'compute_instance', 'name': 'test-vm'},
        {'type': 'resource_group', 'name': 'test-rg'}
    ]
    
    result = generator.generate_from_components(components)
    
    # Verify main.tf
    assert 'azurerm_virtual_network' in result['main.tf'], "Azure VNet resource not found"
    assert 'azurerm_subnet' in result['main.tf'], "Azure subnet resource not found"
    assert 'azurerm_virtual_machine' in result['main.tf'], "Azure VM not found"
    assert 'azurerm_resource_group' in result['main.tf'], "Azure resource group not found"
    assert 'ibm_' not in result['main.tf'], "IBM resources should not appear in Azure provider"
    
    print("✓ Azure provider test passed")
    print(f"Generated {len(generator.resources)} resources")
    return True

def test_kubernetes_provider():
    """Test Kubernetes provider resource generation"""
    print("\n=== Testing Kubernetes Provider ===")
    
    generator = TerraformGenerator(provider='kubernetes')
    
    components = [
        {'type': 'compute_instance', 'name': 'test-deployment'},
        {'type': 'load_balancer', 'name': 'test-service'},
        {'type': 'resource_group', 'name': 'test-namespace'}
    ]
    
    result = generator.generate_from_components(components)
    
    # Verify main.tf
    assert 'kubernetes_deployment' in result['main.tf'], "Kubernetes deployment not found"
    assert 'kubernetes_service' in result['main.tf'], "Kubernetes service not found"
    assert 'kubernetes_namespace' in result['main.tf'], "Kubernetes namespace not found"
    assert 'ibm_' not in result['main.tf'], "IBM resources should not appear in Kubernetes provider"
    
    print("✓ Kubernetes provider test passed")
    print(f"Generated {len(generator.resources)} resources")
    return True

def test_ibm_provider():
    """Test IBM Cloud provider resource generation"""
    print("\n=== Testing IBM Cloud Provider ===")
    
    generator = TerraformGenerator(provider='ibm')
    
    components = [
        {'type': 'vpc', 'name': 'test-vpc'},
        {'type': 'subnet', 'name': 'test-subnet'},
        {'type': 'compute_instance', 'name': 'test-vsi'},
        {'type': 'watson_service', 'name': 'test-watson', 'service': 'watsonx-ai'}
    ]
    
    result = generator.generate_from_components(components)
    
    # Verify main.tf
    assert 'ibm_is_vpc' in result['main.tf'], "IBM VPC resource not found"
    assert 'ibm_is_subnet' in result['main.tf'], "IBM subnet resource not found"
    assert 'ibm_is_instance' in result['main.tf'], "IBM VSI not found"
    assert 'ibm_resource_instance' in result['main.tf'], "IBM Watson service not found"
    
    print("✓ IBM Cloud provider test passed")
    print(f"Generated {len(generator.resources)} resources")
    return True

def test_watson_service_non_ibm():
    """Test that Watson services are skipped for non-IBM providers"""
    print("\n=== Testing Watson Service Skipping ===")
    
    for provider in ['aws', 'google', 'azure', 'kubernetes']:
        generator = TerraformGenerator(provider=provider)
        
        components = [
            {'type': 'watson_service', 'name': 'test-watson', 'service': 'watsonx-ai'}
        ]
        
        result = generator.generate_from_components(components)
        
        # Verify Watson service is skipped
        assert len(generator.resources) == 0, f"Watson service should be skipped for {provider}"
        assert hasattr(generator, 'skipped_resources'), f"Skipped resources not tracked for {provider}"
        assert len(generator.skipped_resources) == 1, f"Watson service not in skipped list for {provider}"
        
        print(f"✓ Watson service correctly skipped for {provider}")
    
    return True

if __name__ == '__main__':
    print("Testing Multi-Provider Resource Generation")
    print("=" * 50)
    
    try:
        test_google_provider()
        test_aws_provider()
        test_azure_provider()
        test_kubernetes_provider()
        test_ibm_provider()
        test_watson_service_non_ibm()
        
        print("\n" + "=" * 50)
        print("✓ All multi-provider tests passed!")
        print("=" * 50)
        sys.exit(0)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Made with Bob
