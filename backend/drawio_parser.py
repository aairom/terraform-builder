# drawio_parser.py - Parser for Draw.io XML files containing IBM Cloud diagrams
"""
Draw.io XML Parser for IBM Cloud Diagrams
Parses Draw.io XML files and extracts IBM Cloud components
"""
import xml.etree.ElementTree as ET
from typing import Dict, List, Any


class DrawioParser:
    """Parser for Draw.io XML files containing cloud diagrams"""
    
    # Mapping of Draw.io shapes to generic resource types
    # These will be converted to provider-specific resources by the generator
    CLOUD_SHAPES = {
        # Core Cloud resources
        'mxgraph.ibm_cloud.ibm-cloud': 'resource_group',
        'mxgraph.ibm.box;prType=cloud': 'resource_group',
        
        # VPC and Networking
        'mxgraph.ibm_cloud.ibm-cloud--vpc': 'vpc',
        'mxgraph.ibm.box;prType=vpc': 'vpc',
        'mxgraph.ibm.vpc': 'vpc',
        'mxgraph.ibm_cloud.ibm-cloud--subnets': 'subnet',
        'mxgraph.ibm_cloud.floating-ip': 'floating_ip',
        'mxgraph.ibm_cloud.load-balancer--vpc': 'load_balancer',
        'mxgraph.ibm_cloud.network--public': 'public_gateway',
        
        # Compute
        'mxgraph.ibm_cloud.server--proxy': 'compute_instance',
        'mxgraph.ibm_cloud.application--web': 'app_service',
        
        # Storage and Databases
        'mxgraph.ibm_cloud.data--base': 'database',
        
        # Watson Services (IBM-specific, will be skipped for other providers)
        'mxgraph.ibm_cloud.ibm-watsonx--orchestrate': 'watson_service',
        'mxgraph.ibm_cloud.watsonx-governance': 'watson_service',
        'mxgraph.ibm_cloud.watsonx-ai': 'watson_service',
        
        # Zones (for organizational purposes)
        'mxgraph.ibm.box;prType=zone': 'zone',
    }
    
    # Service names for IBM Cloud resources
    SERVICE_NAMES = {
        'watsonx--orchestrate': 'watsonx-orchestrate',
        'watsonx-governance': 'watsonx-governance',
        'watsonx-ai': 'watsonx-ai',
    }
    
    def __init__(self):
        self.components = []
        self.connections = []
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Parse a Draw.io XML file and extract IBM Cloud components"""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Find all mxCell elements
            for diagram in root.findall('.//diagram'):
                model = diagram.find('.//mxGraphModel')
                if model is not None:
                    self._parse_model(model)
            
            return {
                'components': self.components,
                'connections': self.connections
            }
        except Exception as e:
            raise Exception(f"Error parsing Draw.io file: {str(e)}")
    
    def parse_content(self, xml_content: str) -> Dict[str, Any]:
        """Parse Draw.io XML content string"""
        try:
            # Log the first 200 characters for debugging
            print(f"[DEBUG] Received XML content (first 200 chars): {xml_content[:200]}")
            print(f"[DEBUG] XML content length: {len(xml_content)}")
            print(f"[DEBUG] XML content type: {type(xml_content)}")
            
            # Validate content
            if not xml_content or not xml_content.strip():
                raise Exception("Empty XML content received")
            
            if not xml_content.strip().startswith('<'):
                raise Exception(f"Not a diagram file (error on line 1 at column 1: Start tag expected, '<' not found). Received: {xml_content[:100]}")
            
            root = ET.fromstring(xml_content)
            
            # Find all mxCell elements
            for diagram in root.findall('.//diagram'):
                model = diagram.find('.//mxGraphModel')
                if model is not None:
                    self._parse_model(model)
            
            return {
                'components': self.components,
                'connections': self.connections
            }
        except ET.ParseError as e:
            print(f"[ERROR] XML Parse Error: {str(e)}")
            print(f"[ERROR] Content that failed: {xml_content[:500]}")
            raise Exception(f"Not a diagram file (error on line 1 at column 1: Start tag expected, '<' not found)")
        except Exception as e:
            print(f"[ERROR] General parsing error: {str(e)}")
            raise Exception(f"Error parsing Draw.io content: {str(e)}")
    
    def _parse_model(self, model: ET.Element):
        """Parse the mxGraphModel element"""
        root_element = model.find('.//root')
        if root_element is None:
            return
        
        for cell in root_element.findall('.//mxCell'):
            self._parse_cell(cell)
    
    def _parse_cell(self, cell: ET.Element):
        """Parse individual mxCell elements"""
        cell_id = cell.get('id')
        if not cell_id:
            return
        
        value = cell.get('value', '')
        style = cell.get('style', '')
        
        # Check if this is a cloud component
        for shape_key, resource_type in self.CLOUD_SHAPES.items():
            if shape_key in style:
                component = self._extract_component(cell_id, value, style, shape_key, resource_type)
                if component:
                    self.components.append(component)
                break
        
        # Check for connections (edges)
        source = cell.get('source')
        target = cell.get('target')
        if source and target:
            self.connections.append({
                'source': source,
                'target': target,
                'id': cell_id
            })
    
    def _extract_component(self, cell_id: str, value: str, style: str, shape_key: str, resource_type: str) -> Dict[str, Any]:
        """Extract component information from a cell"""
        # Determine the service name
        service_name = None
        for key, service in self.SERVICE_NAMES.items():
            if key in value.lower() or key in shape_key:
                service_name = service
                break
        
        # Extract geometry if available
        geometry = self._extract_geometry(style)
        
        component = {
            'id': cell_id,
            'name': value.strip() if value else self._generate_name(shape_key),
            'type': resource_type,
            'shape': shape_key,
            'service': service_name,
            'geometry': geometry
        }
        
        return component
    
    def _extract_geometry(self, style: str) -> Dict[str, Any]:
        """Extract geometry information from style string"""
        geometry = {}
        # This is a simplified extraction - can be enhanced
        return geometry
    
    def _generate_name(self, shape_key: str) -> str:
        """Generate a default name based on the shape type"""
        # Extract the last part of the shape key
        parts = shape_key.split('.')
        if len(parts) > 0:
            name = parts[-1].replace('-', '_').replace('__', '_')
            return name
        return 'unnamed_resource'
    
    def get_resource_summary(self) -> Dict[str, int]:
        """Get a summary of resources by type"""
        summary = {}
        for component in self.components:
            resource_type = component['type']
            summary[resource_type] = summary.get(resource_type, 0) + 1
        return summary

# Made with Bob
