# Multi-Provider Support Documentation

## Overview

The Terraform Builder now supports full multi-provider resource generation. When you select a cloud provider (AWS, Google Cloud, Azure, Kubernetes, or IBM Cloud), the application generates provider-specific Terraform resources that are equivalent to the IBM Cloud diagram components.

## Supported Providers

### 1. IBM Cloud (`ibm`)
- **Provider**: `IBM-Cloud/ibm`
- **Version**: `>= 1.60.0`
- **Documentation**: https://registry.terraform.io/providers/IBM-Cloud/ibm/latest/docs

### 2. Amazon Web Services (`aws`)
- **Provider**: `hashicorp/aws`
- **Version**: `>= 5.0.0`
- **Documentation**: https://registry.terraform.io/providers/hashicorp/aws/latest/docs

### 3. Google Cloud Platform (`google`)
- **Provider**: `hashicorp/google`
- **Version**: `>= 5.0.0`
- **Documentation**: https://registry.terraform.io/providers/hashicorp/google/latest/docs

### 4. Microsoft Azure (`azure`)
- **Provider**: `hashicorp/azurerm`
- **Version**: `>= 3.0.0`
- **Documentation**: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs

### 5. Kubernetes (`kubernetes`)
- **Provider**: `hashicorp/kubernetes`
- **Version**: `>= 2.0.0`
- **Documentation**: https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs

## Resource Mapping

The application maps IBM Cloud diagram components to equivalent resources in other cloud providers:

### VPC/Network Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_vpc` | `aws_vpc` | `google_compute_network` | `azurerm_virtual_network` | N/A |

### Subnet Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_subnet` | `aws_subnet` | `google_compute_subnetwork` | `azurerm_subnet` | N/A |

### Compute Instance Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_instance` | `aws_instance` | `google_compute_instance` | `azurerm_virtual_machine` | `kubernetes_deployment` |

### Load Balancer Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_lb` | `aws_lb` | `google_compute_forwarding_rule` | `azurerm_lb` | `kubernetes_service` |

### Database Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_database` | `aws_db_instance` | `google_sql_database_instance` | `azurerm_postgresql_server` | `kubernetes_stateful_set` |

### Resource Group/Project Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_resource_group` | N/A (uses tags) | `google_project` | `azurerm_resource_group` | `kubernetes_namespace` |

### Floating/Elastic IP Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_floating_ip` | `aws_eip` | `google_compute_address` | `azurerm_public_ip` | N/A |

### Gateway Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_is_public_gateway` | `aws_nat_gateway` | `google_compute_router_nat` | `azurerm_nat_gateway` | N/A |

### Application Service Resources

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_resource_instance` | `aws_elastic_beanstalk_application` | `google_app_engine_application` | `azurerm_app_service` | `kubernetes_deployment` |

### Watson AI Services

| IBM Cloud | AWS | Google Cloud | Azure | Kubernetes |
|-----------|-----|--------------|-------|------------|
| `ibm_resource_instance` | N/A | N/A | N/A | N/A |

**Note**: Watson AI services are IBM Cloud-specific and will be automatically skipped when generating Terraform code for other providers.

## How It Works

1. **Diagram Parsing**: The Draw.io diagram is parsed to extract IBM Cloud components
2. **Generic Type Mapping**: Components are mapped to generic types (e.g., `vpc`, `subnet`, `compute_instance`)
3. **Provider-Specific Generation**: Based on the selected provider, generic types are converted to provider-specific resource types
4. **Configuration Adaptation**: Resource configurations are adapted to match provider-specific requirements

## Example: VPC Resource Generation

### IBM Cloud
```hcl
resource "ibm_is_vpc" "main" {
  name           = var.main_name
  resource_group = var.resource_group_id
  tags           = var.tags
}
```

### AWS
```hcl
resource "aws_vpc" "main" {
  name       = var.main_name
  cidr_block = "10.0.0.0/16"
  tags       = var.tags
}
```

### Google Cloud
```hcl
resource "google_compute_network" "main" {
  name                    = var.main_name
  project                 = var.project_id
  auto_create_subnetworks = false
}
```

### Azure
```hcl
resource "azurerm_virtual_network" "main" {
  name                = var.main_name
  location            = var.location
  resource_group_name = azurerm_resource_group.main.name
  address_space       = ["10.0.0.0/16"]
  tags                = var.tags
}
```

## Provider-Specific Variables

Each provider has its own set of required variables:

### IBM Cloud Variables
- `ibmcloud_api_key`: IBM Cloud API Key (sensitive)
- `region`: IBM Cloud region (default: "us-south")
- `resource_group_id`: Resource group ID
- `tags`: Tags for resources

### AWS Variables
- `region`: AWS region (default: "us-east-1")
- `tags`: Tags for resources (map)

### Google Cloud Variables
- `project_id`: Google Cloud Project ID
- `region`: Google Cloud region (default: "us-central1")
- `labels`: Labels for resources (map)

### Azure Variables
- `subscription_id`: Azure Subscription ID
- `tenant_id`: Azure Tenant ID
- `location`: Azure region (default: "eastus")
- `tags`: Tags for resources (map)

### Kubernetes Variables
- `config_path`: Path to kubeconfig file (default: "~/.kube/config")
- `config_context`: Kubernetes context to use
- `namespace`: Default namespace (default: "default")

## Skipped Resources

When a resource type is not supported by a provider, it will be automatically skipped and documented in the generated `main.tf` file with comments explaining why it was skipped.

Example:
```hcl
# No resources generated.
# This diagram contains IBM Cloud-specific components that are not
# supported by the aws provider.
#
# Skipped IBM Cloud resources:
#   - Watson AI Service (watson_service)
#
# To generate IBM Cloud resources, please select "IBM Cloud" as the provider.
```

## Testing

The multi-provider functionality has been thoroughly tested with:
- Unit tests for each provider
- Integration tests for resource generation
- Validation of generated Terraform code syntax

Run tests with:
```bash
python3 scripts/test_multi_provider.py
```

## Limitations

1. **Provider-Specific Features**: Some provider-specific features may not have direct equivalents in other providers
2. **Configuration Defaults**: Default configurations (like CIDR blocks, regions, instance types) are generic and should be customized for production use
3. **Watson Services**: IBM Watson AI services are only available for IBM Cloud provider
4. **Resource Dependencies**: Complex resource dependencies may need manual adjustment after generation

## Best Practices

1. **Review Generated Code**: Always review and customize the generated Terraform code before applying
2. **Update Defaults**: Modify default values (regions, instance types, CIDR blocks) to match your requirements
3. **Add Dependencies**: Add explicit resource dependencies using `depends_on` where needed
4. **Security**: Never commit sensitive values (API keys, passwords) to version control
5. **Testing**: Test generated Terraform code in a non-production environment first

## Future Enhancements

Planned improvements include:
- Support for more resource types
- Advanced networking configurations
- Security group and firewall rule generation
- Storage and backup resource generation
- Monitoring and logging resource generation