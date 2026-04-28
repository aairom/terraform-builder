"""
Terraform Code Generator for IBM Cloud Resources
Generates Terraform configuration files from parsed Draw.io diagrams
"""
from typing import Dict, List, Any
import json


class TerraformGenerator:
    """Generates Terraform configuration for multiple cloud providers"""
    
    # Provider configurations
    PROVIDER_CONFIGS = {
        'ibm': {
            'source': 'IBM-Cloud/ibm',
            'version': '>= 1.60.0',
            'docs': 'https://registry.terraform.io/providers/IBM-Cloud/ibm/latest/docs'
        },
        'azure': {
            'source': 'hashicorp/azurerm',
            'version': '>= 3.0.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs'
        },
        'google': {
            'source': 'hashicorp/google',
            'version': '>= 5.0.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/google/latest/docs'
        },
        'aws': {
            'source': 'hashicorp/aws',
            'version': '>= 5.0.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/aws/latest/docs'
        },
        'kubernetes': {
            'source': 'hashicorp/kubernetes',
            'version': '>= 2.0.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs'
        },
        'terraform': {
            'source': 'hashicorp/tfe',
            'version': '>= 0.50.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/tfe/latest/docs'
        },
        'instana': {
            'source': 'instana/instana',
            'version': '>= 3.0.0',
            'docs': 'https://registry.terraform.io/providers/instana/instana/latest/docs'
        },
        'vault': {
            'source': 'hashicorp/vault',
            'version': '>= 4.0.0',
            'docs': 'https://registry.terraform.io/providers/hashicorp/vault/latest/docs'
        },
        'turbonomic': {
            'source': 'IBM/turbonomic',
            'version': '>= 1.0.0',
            'docs': 'https://registry.terraform.io/providers/IBM/turbonomic/latest/docs'
        }
    }
    
    def __init__(self, provider='ibm', custom_provider_url=None):
        self.provider = provider
        self.custom_provider_url = custom_provider_url
        self.custom_provider_config = None
        
        # If custom provider URL is provided, parse it
        if custom_provider_url and provider == 'other':
            self.custom_provider_config = self._parse_custom_provider_url(custom_provider_url)
            if self.custom_provider_config:
                self.provider = self.custom_provider_config['name']
        
        self.resources = []
        self.variables = {}
        self.providers = {}
    
    def _parse_custom_provider_url(self, url: str) -> Dict[str, str] | None:
        """Parse a GitHub provider URL and extract provider information
        
        Expected format: https://github.com/{org}/{repo}
        Where repo is typically: terraform-provider-{name}
        
        Returns:
            Dict with 'name', 'source', 'version', and 'docs' keys
        """
        import re
        
        # Match GitHub URL pattern
        pattern = r'https://github\.com/([\w-]+)/(terraform-provider-([\w-]+))'
        match = re.match(pattern, url)
        
        if not match:
            return None
        
        org = match.group(1)
        repo = match.group(2)
        provider_name = match.group(3)
        
        # Build provider configuration
        return {
            'name': provider_name,
            'source': f'{org}/{provider_name}',
            'version': '>= 1.0.0',  # Default version constraint
            'docs': f'https://registry.terraform.io/providers/{org}/{provider_name}/latest/docs',
            'github_url': url
        }
    
    def generate_from_components(self, components: List[Dict[str, Any]]) -> Dict[str, str]:
        """Generate Terraform files from parsed components"""
        self.resources = []
        self.variables = {}
        
        # Process each component
        for idx, component in enumerate(components):
            resource = self._generate_resource(component, idx)
            if resource:
                self.resources.append(resource)
        
        # Generate the three required files
        main_tf = self._generate_main_tf()
        variables_tf = self._generate_variables_tf()
        providers_tf = self._generate_providers_tf()
        
        return {
            'main.tf': main_tf,
            'variables.tf': variables_tf,
            'providers.tf': providers_tf
        }
    
    def _generate_resource(self, component: Dict[str, Any], idx: int) -> Dict[str, Any] | None:
        """Generate a Terraform resource from a component"""
        generic_type = component.get('type')  # Generic type from parser (vpc, resource_group, watson_service)
        name = component.get('name', f'resource_{idx}')
        service = component.get('service')
        
        # Sanitize name for Terraform
        tf_name = self._sanitize_name(name)
        
        # Map generic types to provider-specific resource types
        # For IBM provider, generate IBM resources
        if self.provider == 'ibm':
            if generic_type == 'vpc':
                return self._generate_vpc_resource(tf_name, name)
            elif generic_type == 'watson_service':
                return self._generate_resource_instance(tf_name, name, service or 'watsonx-ai')
            elif generic_type == 'resource_group':
                return self._generate_resource_group(tf_name, name)
        else:
            # For non-IBM providers, track that we're skipping IBM-specific components
            # These generic types (vpc, watson_service, resource_group) are IBM-specific in this context
            if generic_type in ['vpc', 'watson_service', 'resource_group', 'subnet', 'floating_ip',
                               'load_balancer', 'public_gateway', 'compute_instance', 'app_service',
                               'database', 'zone']:
                if not hasattr(self, 'skipped_resources'):
                    self.skipped_resources = []
                self.skipped_resources.append({
                    'name': name,
                    'type': generic_type
                })
                return None
        
        return None
    
    def _generate_vpc_resource(self, tf_name: str, display_name: str) -> Dict[str, Any]:
        """Generate VPC resource configuration"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} VPC',
            'type': 'string',
            'default': display_name
        }
        
        return {
            'type': 'ibm_is_vpc',
            'name': tf_name,
            'config': {
                'name': f'var.{tf_name}_name',
                'resource_group': 'var.resource_group_id',
                'tags': ['var.tags']
            }
        }
    
    def _generate_resource_instance(self, tf_name: str, display_name: str, service: str) -> Dict[str, Any]:
        """Generate resource instance configuration for Watson services"""
        if not service:
            service = 'watsonx-ai'
        
        # Map service names to IBM Cloud service names
        service_map = {
            'watsonx-orchestrate': 'watsonx-orchestrate',
            'watsonx-governance': 'watsonx-governance',
            'watsonx-ai': 'watsonx-ai'
        }
        
        service_name = service_map.get(service, service)
        
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} instance',
            'type': 'string',
            'default': display_name
        }
        
        self.variables[f'{tf_name}_plan'] = {
            'description': f'Service plan for {display_name}',
            'type': 'string',
            'default': 'lite'
        }
        
        return {
            'type': 'ibm_resource_instance',
            'name': tf_name,
            'config': {
                'name': f'var.{tf_name}_name',
                'service': f'"{service_name}"',
                'plan': f'var.{tf_name}_plan',
                'location': 'var.region',
                'resource_group_id': 'var.resource_group_id',
                'tags': ['var.tags']
            }
        }
    
    def _generate_resource_group(self, tf_name: str, display_name: str) -> Dict[str, Any]:
        """Generate resource group configuration"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} resource group',
            'type': 'string',
            'default': display_name
        }
        
        return {
            'type': 'ibm_resource_group',
            'name': tf_name,
            'config': {
                'name': f'var.{tf_name}_name'
            }
        }
    
    def _generate_main_tf(self) -> str:
        """Generate main.tf content"""
        # Use custom provider config if available, otherwise use predefined
        if self.custom_provider_config:
            provider_config = self.custom_provider_config
            provider_name = self.custom_provider_config['name']
        else:
            provider_config = self.PROVIDER_CONFIGS.get(self.provider, self.PROVIDER_CONFIGS['ibm'])
            provider_name = self.provider
        
        lines = [
            f'# {provider_name.upper()} Terraform Configuration',
            '# Generated from Draw.io diagram',
            f'# Provider: {provider_name}',
            f'# Documentation: {provider_config["docs"]}',
            '',
            '# Terraform configuration',
            'terraform {',
            '  required_version = ">= 1.0"',
            '  required_providers {',
            f'    {provider_name} = {{',
            f'      source  = "{provider_config["source"]}"',
            f'      version = "{provider_config["version"]}"',
            '    }',
            '  }',
            '}',
            ''
        ]
        
        # Add resources
        if self.resources:
            for resource in self.resources:
                lines.extend(self._format_resource(resource))
                lines.append('')
        else:
            # No resources generated - add helpful message
            lines.append('# No resources generated.')
            if hasattr(self, 'skipped_resources') and self.skipped_resources:
                lines.append('# This diagram contains IBM Cloud-specific components that are not')
                lines.append(f'# supported by the {provider_name} provider.')
                lines.append('#')
                lines.append('# Skipped IBM Cloud resources:')
                for skipped in self.skipped_resources:
                    lines.append(f'#   - {skipped["name"]} ({skipped["type"]})')
                lines.append('#')
                lines.append('# To generate IBM Cloud resources, please select "IBM Cloud" as the provider.')
            lines.append('')
        
        return '\n'.join(lines)
    
    def _format_resource(self, resource: Dict[str, Any]) -> List[str]:
        """Format a resource as Terraform HCL"""
        lines = [
            f'resource "{resource["type"]}" "{resource["name"]}" {{'
        ]
        
        for key, value in resource['config'].items():
            if isinstance(value, list):
                lines.append(f'  {key} = {value[0]}')
            else:
                lines.append(f'  {key} = {value}')
        
        lines.append('}')
        return lines
    
    def _generate_variables_tf(self) -> str:
        """Generate variables.tf content"""
        provider_vars = self._get_provider_variables()
        
        lines = [
            f'# Variables for {self.provider.upper()} resources',
            '# Generated from Draw.io diagram',
            ''
        ]
        
        # Add provider-specific variables
        lines.extend(provider_vars)
        lines.append('')
        
        # Add component-specific variables
        for var_name, var_config in self.variables.items():
            lines.append(f'variable "{var_name}" {{')
            lines.append(f'  description = "{var_config["description"]}"')
            lines.append(f'  type        = {var_config["type"]}')
            if 'default' in var_config:
                if isinstance(var_config['default'], str):
                    lines.append(f'  default     = "{var_config["default"]}"')
                else:
                    lines.append(f'  default     = {var_config["default"]}')
            lines.append('}')
            lines.append('')
        
        return '\n'.join(lines)
    
    def _generate_providers_tf(self) -> str:
        """Generate providers.tf content"""
        provider_config = self._get_provider_config()
        
        lines = [
            f'# {self.provider.upper()} Provider Configuration',
            '# Generated from Draw.io diagram',
            ''
        ]
        
        lines.extend(provider_config)
        lines.append('')
        
        return '\n'.join(lines)
    
    def _get_provider_variables(self) -> List[str]:
        """Get provider-specific variables"""
        # For custom providers, return generic variables
        if self.custom_provider_config:
            return [
                'variable "api_key" {',
                '  description = "API Key for authentication"',
                '  type        = string',
                '  sensitive   = true',
                '}',
                '',
                'variable "region" {',
                '  description = "Region for resources"',
                '  type        = string',
                '  default     = "us-south"',
                '}',
                '',
                'variable "tags" {',
                '  description = "Tags for resources"',
                '  type        = list(string)',
                '  default     = ["terraform", "drawio-generated"]',
                '}'
            ]
        
        if self.provider == 'ibm':
            return [
                'variable "ibmcloud_api_key" {',
                '  description = "IBM Cloud API Key"',
                '  type        = string',
                '  sensitive   = true',
                '}',
                '',
                'variable "region" {',
                '  description = "IBM Cloud region"',
                '  type        = string',
                '  default     = "us-south"',
                '}',
                '',
                'variable "resource_group_id" {',
                '  description = "Resource group ID"',
                '  type        = string',
                '}',
                '',
                'variable "tags" {',
                '  description = "Tags for resources"',
                '  type        = list(string)',
                '  default     = ["terraform", "drawio-generated"]',
                '}'
            ]
        elif self.provider == 'azure':
            return [
                'variable "subscription_id" {',
                '  description = "Azure Subscription ID"',
                '  type        = string',
                '}',
                '',
                'variable "tenant_id" {',
                '  description = "Azure Tenant ID"',
                '  type        = string',
                '}',
                '',
                'variable "location" {',
                '  description = "Azure region"',
                '  type        = string',
                '  default     = "eastus"',
                '}',
                '',
                'variable "tags" {',
                '  description = "Tags for resources"',
                '  type        = map(string)',
                '  default     = {',
                '    Environment = "Development"',
                '    ManagedBy   = "Terraform"',
                '  }',
                '}'
            ]
        elif self.provider == 'google':
            return [
                'variable "project_id" {',
                '  description = "Google Cloud Project ID"',
                '  type        = string',
                '}',
                '',
                'variable "region" {',
                '  description = "Google Cloud region"',
                '  type        = string',
                '  default     = "us-central1"',
                '}',
                '',
                'variable "labels" {',
                '  description = "Labels for resources"',
                '  type        = map(string)',
                '  default     = {',
                '    environment = "development"',
                '    managed_by  = "terraform"',
                '  }',
                '}'
            ]
        elif self.provider == 'aws':
            return [
                'variable "region" {',
                '  description = "AWS region"',
                '  type        = string',
                '  default     = "us-east-1"',
                '}',
                '',
                'variable "tags" {',
                '  description = "Tags for resources"',
                '  type        = map(string)',
                '  default     = {',
                '    Environment = "Development"',
                '    ManagedBy   = "Terraform"',
                '  }',
                '}'
            ]
        elif self.provider == 'kubernetes':
            return [
                'variable "config_path" {',
                '  description = "Path to kubeconfig file"',
                '  type        = string',
                '  default     = "~/.kube/config"',
                '}',
                '',
                'variable "config_context" {',
                '  description = "Kubernetes context to use"',
                '  type        = string',
                '  default     = ""',
                '}',
                '',
                'variable "namespace" {',
                '  description = "Default namespace"',
                '  type        = string',
                '  default     = "default"',
                '}'
            ]
        elif self.provider == 'terraform':
            return [
                'variable "tfe_token" {',
                '  description = "Terraform Cloud/Enterprise API Token"',
                '  type        = string',
                '  sensitive   = true',
                '}',
                '',
                'variable "tfe_hostname" {',
                '  description = "Terraform Cloud/Enterprise hostname"',
                '  type        = string',
                '  default     = "app.terraform.io"',
                '}',
                '',
                'variable "organization" {',
                '  description = "Terraform Cloud/Enterprise organization name"',
                '  type        = string',
                '}'
            ]
        
        return []
    
    def _get_provider_config(self) -> List[str]:
        """Get provider-specific configuration"""
        # For custom providers, return generic configuration
        if self.custom_provider_config:
            provider_name = self.custom_provider_config['name']
            return [
                f'provider "{provider_name}" {{',
                '  # Configure provider-specific settings here',
                '  # Refer to provider documentation for available options',
                f'  # Documentation: {self.custom_provider_config["docs"]}',
                '}'
            ]
        
        if self.provider == 'ibm':
            return [
                'provider "ibm" {',
                '  ibmcloud_api_key = var.ibmcloud_api_key',
                '  region           = var.region',
                '}'
            ]
        elif self.provider == 'azure':
            return [
                'provider "azurerm" {',
                '  features {}',
                '  subscription_id = var.subscription_id',
                '  tenant_id       = var.tenant_id',
                '}'
            ]
        elif self.provider == 'google':
            return [
                'provider "google" {',
                '  project = var.project_id',
                '  region  = var.region',
                '}'
            ]
        elif self.provider == 'aws':
            return [
                'provider "aws" {',
                '  region = var.region',
                '}'
            ]
        elif self.provider == 'kubernetes':
            return [
                'provider "kubernetes" {',
                '  config_path    = var.config_path',
                '  config_context = var.config_context',
                '}'
            ]
        elif self.provider == 'terraform':
            return [
                'provider "tfe" {',
                '  token    = var.tfe_token',
                '  hostname = var.tfe_hostname',
                '}'
            ]
        
        return []
    
    def _sanitize_name(self, name: str) -> str:
        """Sanitize a name for use in Terraform"""
        # Remove special characters and replace spaces with underscores
        sanitized = name.lower()
        sanitized = sanitized.replace(' ', '_')
        sanitized = sanitized.replace('-', '_')
        sanitized = sanitized.replace('.', '_')
        # Remove any non-alphanumeric characters except underscores
        sanitized = ''.join(c for c in sanitized if c.isalnum() or c == '_')
        # Ensure it starts with a letter
        if sanitized and not sanitized[0].isalpha():
            sanitized = 'res_' + sanitized
        return sanitized or 'unnamed_resource'

# Made with Bob
