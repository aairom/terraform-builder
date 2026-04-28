# Multi-Provider Support

## Overview

The Terraform Builder now supports generating Terraform configurations for multiple cloud providers from Draw.io diagrams. The application intelligently maps IBM Cloud diagram shapes to equivalent resources in other cloud providers.

## Supported Providers

1. **IBM Cloud** - Full support for all IBM Cloud resources
2. **AWS** - Amazon Web Services
3. **Google Cloud** - Google Cloud Platform
4. **Azure** - Microsoft Azure
5. **Kubernetes** - Kubernetes resources
6. **Terraform Cloud** - Terraform Enterprise/Cloud

## How It Works

### 1. Provider-Agnostic Parsing

The parser recognizes IBM Cloud shapes from Draw.io diagrams but maps them to **generic resource types**:

- `mxgraph.ibm.vpc` → `vpc` (generic)
- `mxgraph.ibm_cloud.ibm-cloud--subnets` → `subnet` (generic)
- `mxgraph.ibm_cloud.server--proxy` → `compute_instance` (generic)
- `mxgraph.ibm_cloud.data--base` → `database` (generic)

### 2. Provider-Specific Generation

The generator then converts these generic types to provider-specific resources:

#### VPC Resources

| Generic Type | IBM | AWS | Google | Azure |
|--------------|-----|-----|--------|-------|
| `vpc` | `ibm_is_vpc` | `aws_vpc` | `google_compute_network` | `azurerm_virtual_network` |

#### Compute Resources

| Generic Type | IBM | AWS | Google | Azure |
|--------------|-----|-----|--------|-------|
| `compute_instance` | `ibm_is_instance` | `aws_instance` | `google_compute_instance` | `azurerm_linux_virtual_machine` |

#### Database Resources

| Generic Type | IBM | AWS | Google | Azure |
|--------------|-----|-----|--------|-------|
| `database` | `ibm_database` | `aws_db_instance` | `google_sql_database_instance` | `azurerm_postgresql_server` |

#### Network Resources

| Generic Type | IBM | AWS | Google | Azure |
|--------------|-----|-----|--------|-------|
| `subnet` | `ibm_is_subnet` | `aws_subnet` | `google_compute_subnetwork` | `azurerm_subnet` |
| `load_balancer` | `ibm_is_lb` | `aws_lb` | `google_compute_forwarding_rule` | `azurerm_lb` |
| `floating_ip` | `ibm_is_floating_ip` | `aws_eip` | `google_compute_address` | `azurerm_public_ip` |
| `public_gateway` | `ibm_is_public_gateway` | `aws_nat_gateway` | `google_compute_router_nat` | `azurerm_nat_gateway` |

#### Resource Groups

| Generic Type | IBM | AWS | Google | Azure |
|--------------|-----|-----|--------|-------|
| `resource_group` | `ibm_resource_group` | N/A | N/A | `azurerm_resource_group` |

**Note**: AWS and Google Cloud don't have direct equivalents to resource groups, so these are skipped for those providers.

### 3. IBM-Specific Resources

Watson AI services (watsonx.ai, watsonx.orchestrate, watsonx.governance) are **IBM-specific** and will be skipped when generating configurations for other providers. Users will see a warning notification when this occurs.

## Example Outputs

### AWS Example

```terraform
# AWS Terraform Configuration
# Generated from Draw.io diagram
# Provider: aws
# Documentation: https://registry.terraform.io/providers/hashicorp/aws/latest/docs

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0.0"
    }
  }
}

resource "aws_vpc" "vpc" {
  cidr_block = "10.0.0.0/16"
  tags = {
    Name = var.vpc_name
  }
}

resource "aws_subnet" "subnet" {
  vpc_id            = aws_vpc.vpc.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = var.availability_zone
  tags = {
    Name = var.subnet_name
  }
}
```

### Google Cloud Example

```terraform
# GOOGLE Terraform Configuration
# Generated from Draw.io diagram
# Provider: google
# Documentation: https://registry.terraform.io/providers/hashicorp/google/latest/docs

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0.0"
    }
  }
}

resource "google_compute_network" "vpc" {
  name                    = var.vpc_name
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "subnet" {
  name          = var.subnet_name
  network       = google_compute_network.vpc.id
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
}
```

### Azure Example

```terraform
# AZURE Terraform Configuration
# Generated from Draw.io diagram
# Provider: azure
# Documentation: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs

terraform {
  required_version = ">= 1.0"
  required_providers {
    azure = {
      source  = "hashicorp/azurerm"
      version = ">= 3.0.0"
    }
  }
}

resource "azurerm_resource_group" "rg" {
  name     = var.rg_name
  location = var.location
}

resource "azurerm_virtual_network" "vpc" {
  name                = var.vpc_name
  resource_group_name = var.resource_group_name
  location            = var.location
  address_space       = ["10.0.0.0/16"]
}

resource "azurerm_subnet" "subnet" {
  name                 = var.subnet_name
  resource_group_name  = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.vpc.name
  address_prefixes     = ["10.0.1.0/24"]
}
```

## Usage

1. Create a Draw.io diagram using IBM Cloud shapes
2. Upload the diagram to the Terraform Builder
3. Select your target cloud provider (AWS, Google, Azure, etc.)
4. Click "Generate Terraform"
5. Download the generated provider-specific Terraform configuration

## Limitations

- Watson AI services are IBM-specific and cannot be mapped to other providers
- Some provider-specific features may not have direct equivalents
- Generated configurations provide a starting point and may need customization
- Resource groups are only supported for IBM Cloud and Azure

## Future Enhancements

- Support for provider-specific diagram shapes (AWS, Google, Azure icons)
- More granular resource type mappings
- Cross-provider migration guides
- Hybrid/multi-cloud configurations