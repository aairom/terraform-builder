# terraform_generator.py - Generates Terraform code from parsed diagrams
"""
Terraform Code Generator for IBM Cloud Resources
Generates Terraform configuration files from parsed Draw.io diagrams
"""
from typing import Dict, List, Any
import json


class TerraformGenerator:
    """Generates Terraform configuration for multiple cloud providers"""
    
    # Resource type mappings: generic type -> provider-specific resource type
    RESOURCE_MAPPINGS = {
        'vpc': {
            'ibm': 'ibm_is_vpc',
            'aws': 'aws_vpc',
            'google': 'google_compute_network',
            'azure': 'azurerm_virtual_network',
            'kubernetes': None  # K8s doesn't have VPC concept
        },
        'subnet': {
            'ibm': 'ibm_is_subnet',
            'aws': 'aws_subnet',
            'google': 'google_compute_subnetwork',
            'azure': 'azurerm_subnet',
            'kubernetes': None
        },
        'compute_instance': {
            'ibm': 'ibm_is_instance',
            'aws': 'aws_instance',
            'google': 'google_compute_instance',
            'azure': 'azurerm_virtual_machine',
            'kubernetes': 'kubernetes_deployment'
        },
        'load_balancer': {
            'ibm': 'ibm_is_lb',
            'aws': 'aws_lb',
            'google': 'google_compute_forwarding_rule',
            'azure': 'azurerm_lb',
            'kubernetes': 'kubernetes_service'
        },
        'database': {
            'ibm': 'ibm_database',
            'aws': 'aws_db_instance',
            'google': 'google_sql_database_instance',
            'azure': 'azurerm_postgresql_server',
            'kubernetes': 'kubernetes_stateful_set'
        },
        'resource_group': {
            'ibm': 'ibm_resource_group',
            'aws': None,  # AWS uses tags instead
            'google': 'google_project',
            'azure': 'azurerm_resource_group',
            'kubernetes': 'kubernetes_namespace'
        },
        'floating_ip': {
            'ibm': 'ibm_is_floating_ip',
            'aws': 'aws_eip',
            'google': 'google_compute_address',
            'azure': 'azurerm_public_ip',
            'kubernetes': None
        },
        'public_gateway': {
            'ibm': 'ibm_is_public_gateway',
            'aws': 'aws_nat_gateway',
            'google': 'google_compute_router_nat',
            'azure': 'azurerm_nat_gateway',
            'kubernetes': None
        },
        'app_service': {
            'ibm': 'ibm_resource_instance',
            'aws': 'aws_elastic_beanstalk_application',
            'google': 'google_app_engine_application',
            'azure': 'azurerm_app_service',
            'kubernetes': 'kubernetes_deployment'
        },
        'watson_service': {
            'ibm': 'ibm_resource_instance',
            'aws': None,  # AWS doesn't have Watson equivalent
            'google': None,  # Google doesn't have Watson equivalent
            'azure': None,  # Azure doesn't have Watson equivalent
            'kubernetes': None
        },
        'zone': {
            'ibm': None,  # Organizational only
            'aws': None,
            'google': 'google_compute_zone',
            'azure': None,
            'kubernetes': None
        }
    }
    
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
        generic_type = component.get('type')  # Generic type from parser
        name = component.get('name', f'resource_{idx}')
        service = component.get('service')
        
        # Sanitize name for Terraform
        tf_name = self._sanitize_name(name)
        
        # Get provider-specific resource type from mapping
        if generic_type not in self.RESOURCE_MAPPINGS:
            return None
            
        provider_resource_type = self.RESOURCE_MAPPINGS[generic_type].get(self.provider)
        
        # If this resource type is not supported by the provider, skip it
        if provider_resource_type is None:
            if not hasattr(self, 'skipped_resources'):
                self.skipped_resources = []
            self.skipped_resources.append({
                'name': name,
                'type': generic_type,
                'reason': f'Not supported by {self.provider} provider'
            })
            return None
        
        # Generate provider-specific resource based on generic type
        if generic_type == 'vpc':
            return self._generate_vpc_resource_multi(tf_name, name, provider_resource_type)
        elif generic_type == 'subnet':
            return self._generate_subnet_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'compute_instance':
            return self._generate_compute_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'load_balancer':
            return self._generate_load_balancer_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'database':
            return self._generate_database_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'resource_group':
            return self._generate_resource_group_multi(tf_name, name, provider_resource_type)
        elif generic_type == 'floating_ip':
            return self._generate_floating_ip_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'public_gateway':
            return self._generate_gateway_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'app_service':
            return self._generate_app_service_resource(tf_name, name, provider_resource_type)
        elif generic_type == 'watson_service':
            return self._generate_watson_service_resource(tf_name, name, service or '', provider_resource_type)
        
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
        
        service_map = {
            'watsonx-orchestrate': 'watsonx-orchestrate',
            'watsonx-governance': 'watsonx-governance',
            'watsonx-ai': 'watsonx-ai'
        }
        
        service_name = service_map.get(service, service)
        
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
    
    # Multi-provider resource generators
    
    def _generate_vpc_resource_multi(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate VPC/Network resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} network',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        # Provider-specific configurations
        if self.provider == 'ibm':
            config['resource_group'] = 'var.resource_group_id'
            config['tags'] = 'var.tags'
        elif self.provider == 'aws':
            config['cidr_block'] = '"10.0.0.0/16"'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['project'] = 'var.project_id'
            config['auto_create_subnetworks'] = 'false'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['address_space'] = '["10.0.0.0/16"]'
            config['tags'] = 'var.tags'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_subnet_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate subnet resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} subnet',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['vpc'] = 'ibm_is_vpc.main.id'
            config['zone'] = '"us-south-1"'
            config['ipv4_cidr_block'] = '"10.0.1.0/24"'
        elif self.provider == 'aws':
            config['vpc_id'] = 'aws_vpc.main.id'
            config['cidr_block'] = '"10.0.1.0/24"'
            config['availability_zone'] = '"us-east-1a"'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['network'] = 'google_compute_network.main.id'
            config['ip_cidr_range'] = '"10.0.1.0/24"'
            config['region'] = 'var.region'
        elif self.provider == 'azure':
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['virtual_network_name'] = 'azurerm_virtual_network.main.name'
            config['address_prefixes'] = '["10.0.1.0/24"]'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_compute_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate compute instance resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} instance',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['profile'] = '"cx2-2x4"'
            config['image'] = '"r006-14140f94-fcc4-11e9-96e7-a72723715315"'
            config['zone'] = '"us-south-1"'
            config['vpc'] = 'ibm_is_vpc.main.id'
            config['primary_network_interface'] = '{subnet = ibm_is_subnet.main.id}'
        elif self.provider == 'aws':
            config['ami'] = '"ami-0c55b159cbfafe1f0"'
            config['instance_type'] = '"t2.micro"'
            config['subnet_id'] = 'aws_subnet.main.id'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['machine_type'] = '"e2-medium"'
            config['zone'] = '"us-central1-a"'
            config['boot_disk'] = '{initialize_params {image = "debian-cloud/debian-11"}}'
            config['network_interface'] = '{network = google_compute_network.main.id, subnetwork = google_compute_subnetwork.main.id}'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['network_interface_ids'] = '[azurerm_network_interface.main.id]'
            config['vm_size'] = '"Standard_B2s"'
            config['os_disk'] = '{caching = "ReadWrite", storage_account_type = "Standard_LRS"}'
        elif self.provider == 'kubernetes':
            config['metadata'] = '{name = var.%s_name, namespace = var.namespace}' % tf_name
            config['spec'] = '{replicas = 2, selector {match_labels = {app = var.%s_name}}, template {metadata {labels = {app = var.%s_name}}, spec {container {name = var.%s_name, image = "nginx:latest"}}}}' % (tf_name, tf_name, tf_name)
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_load_balancer_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate load balancer resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} load balancer',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['subnets'] = '[ibm_is_subnet.main.id]'
        elif self.provider == 'aws':
            config['load_balancer_type'] = '"application"'
            config['subnets'] = '[aws_subnet.main.id]'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['ip_protocol'] = '"TCP"'
            config['port_range'] = '"80"'
            config['target'] = 'google_compute_target_pool.main.self_link'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
        elif self.provider == 'kubernetes':
            config['metadata'] = '{name = var.%s_name, namespace = var.namespace}' % tf_name
            config['spec'] = '{type = "LoadBalancer", selector = {app = "myapp"}, port {port = 80, target_port = 8080}}'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_database_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate database resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} database',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['service'] = '"databases-for-postgresql"'
            config['plan'] = '"standard"'
            config['location'] = 'var.region'
            config['resource_group_id'] = 'var.resource_group_id'
        elif self.provider == 'aws':
            config['engine'] = '"postgres"'
            config['engine_version'] = '"14.7"'
            config['instance_class'] = '"db.t3.micro"'
            config['allocated_storage'] = '20'
            config['username'] = '"admin"'
            config['password'] = '"changeme"'
            config['skip_final_snapshot'] = 'true'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['database_version'] = '"POSTGRES_14"'
            config['region'] = 'var.region'
            config['settings'] = '{tier = "db-f1-micro"}'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['sku_name'] = '"B_Gen5_1"'
            config['version'] = '"11"'
            config['administrator_login'] = '"psqladmin"'
            config['administrator_login_password'] = '"H@Sh1CoR3!"'
        elif self.provider == 'kubernetes':
            config['metadata'] = '{name = var.%s_name, namespace = var.namespace}' % tf_name
            config['spec'] = '{replicas = 1, selector {match_labels = {app = "database"}}, template {metadata {labels = {app = "database"}}, spec {container {name = "postgres", image = "postgres:14"}}}}'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_resource_group_multi(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate resource group/namespace for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} resource group',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            pass  # IBM resource group only needs name
        elif self.provider == 'google':
            config['project_id'] = f'var.{tf_name}_name'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
        elif self.provider == 'kubernetes':
            config['metadata'] = '{name = var.%s_name}' % tf_name
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_floating_ip_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate floating/elastic IP resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} IP',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['zone'] = '"us-south-1"'
        elif self.provider == 'aws':
            config['vpc'] = 'true'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['region'] = 'var.region'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['allocation_method'] = '"Static"'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_gateway_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate NAT gateway resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} gateway',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['vpc'] = 'ibm_is_vpc.main.id'
            config['zone'] = '"us-south-1"'
        elif self.provider == 'aws':
            config['subnet_id'] = 'aws_subnet.main.id'
            config['allocation_id'] = 'aws_eip.main.id'
            config['tags'] = 'var.tags'
        elif self.provider == 'google':
            config['router'] = 'google_compute_router.main.name'
            config['region'] = 'var.region'
            config['nat_ip_allocate_option'] = '"AUTO_ONLY"'
            config['source_subnetwork_ip_ranges_to_nat'] = '"ALL_SUBNETWORKS_ALL_IP_RANGES"'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_app_service_resource(self, tf_name: str, display_name: str, resource_type: str) -> Dict[str, Any]:
        """Generate application service resource for any provider"""
        self.variables[f'{tf_name}_name'] = {
            'description': f'Name for the {display_name} application',
            'type': 'string',
            'default': display_name
        }
        
        config = {'name': f'var.{tf_name}_name'}
        
        if self.provider == 'ibm':
            config['service'] = '"cloud-object-storage"'
            config['plan'] = '"lite"'
            config['location'] = 'var.region'
        elif self.provider == 'aws':
            config['description'] = f'"{display_name} application"'
        elif self.provider == 'google':
            config['location_id'] = 'var.region'
        elif self.provider == 'azure':
            config['location'] = 'var.location'
            config['resource_group_name'] = 'azurerm_resource_group.main.name'
            config['app_service_plan_id'] = 'azurerm_app_service_plan.main.id'
        elif self.provider == 'kubernetes':
            config['metadata'] = '{name = var.%s_name, namespace = var.namespace}' % tf_name
            config['spec'] = '{replicas = 3, selector {match_labels = {app = var.%s_name}}, template {metadata {labels = {app = var.%s_name}}, spec {container {name = var.%s_name, image = "nginx:latest", port {container_port = 80}}}}}' % (tf_name, tf_name, tf_name)
        
        return {'type': resource_type, 'name': tf_name, 'config': config}
    
    def _generate_watson_service_resource(self, tf_name: str, display_name: str, service: str, resource_type: str) -> Dict[str, Any] | None:
        """Generate Watson service resource (IBM only)"""
        if self.provider != 'ibm':
            return None
            
        return self._generate_resource_instance(tf_name, display_name, service or 'watsonx-ai')
    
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
