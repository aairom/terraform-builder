"""
Flask Backend for Terraform Builder Application
Provides API endpoints for parsing Draw.io diagrams and generating Terraform code
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from drawio_parser import DrawioParser
from terraform_generator import TerraformGenerator

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Initialize parsers and generators
parser = DrawioParser()
generator = TerraformGenerator()


@app.route('/')
def index():
    """Serve the main application page"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/parse', methods=['POST'])
def parse_diagram():
    """Parse a Draw.io diagram and return components"""
    try:
        if 'file' in request.files:
            # Handle file upload
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Save temporarily and parse
            temp_path = '/tmp/temp_diagram.drawio'
            file.save(temp_path)
            
            result = parser.parse_file(temp_path)
            os.remove(temp_path)
            
        elif 'content' in request.json:
            # Handle XML content
            content = request.json['content']
            result = parser.parse_content(content)
        else:
            return jsonify({'error': 'No diagram data provided'}), 400
        
        return jsonify({
            'success': True,
            'components': result['components'],
            'connections': result['connections'],
            'summary': parser.get_resource_summary()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate', methods=['POST'])
def generate_terraform():
    """Generate Terraform code from parsed components"""
    try:
        data = request.json
        components = data.get('components', [])
        provider = data.get('provider', 'ibm')
        
        if not components:
            return jsonify({'error': 'No components provided'}), 400
        
        # Create generator with selected provider
        gen = TerraformGenerator(provider=provider)
        
        # Generate Terraform files
        terraform_files = gen.generate_from_components(components)
        
        return jsonify({
            'success': True,
            'files': terraform_files
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/parse-and-generate', methods=['POST'])
def parse_and_generate():
    """Parse diagram and generate Terraform code in one step"""
    try:
        provider = 'ibm'  # Default provider
        custom_provider_url = None
        
        if 'file' in request.files:
            # Handle file upload
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Save temporarily and parse
            temp_path = '/tmp/temp_diagram.drawio'
            file.save(temp_path)
            
            result = parser.parse_file(temp_path)
            os.remove(temp_path)
            
            # Get provider from form data if available
            provider = request.form.get('provider', 'ibm')
            custom_provider_url = request.form.get('custom_provider_url')
            
        elif 'content' in request.json:
            # Handle XML content
            content = request.json['content']
            provider = request.json.get('provider', 'ibm')
            custom_provider_url = request.json.get('custom_provider_url')
            result = parser.parse_content(content)
        else:
            return jsonify({'error': 'No diagram data provided'}), 400
        
        # Create generator with selected provider and custom URL if provided
        gen = TerraformGenerator(provider=provider, custom_provider_url=custom_provider_url)
        
        # Generate Terraform files
        terraform_files = gen.generate_from_components(result['components'])
        
        response_data = {
            'success': True,
            'components': result['components'],
            'connections': result['connections'],
            'summary': parser.get_resource_summary(),
            'terraform': terraform_files,
            'provider': provider
        }
        
        # Add custom provider info if used
        if custom_provider_url and gen.custom_provider_config:
            response_data['custom_provider'] = gen.custom_provider_config
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'terraform-builder-api'
    })


@app.route('/api/diagram-preview', methods=['POST'])
def diagram_preview():
    """Generate a preview URL for the diagram"""
    try:
        data = request.json
        content = data.get('content', '')
        
        if not content:
            return jsonify({'error': 'No diagram content provided'}), 400
        
        # Return the content for client-side rendering
        return jsonify({
            'success': True,
            'content': content,
            'preview_available': True
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Run the Flask app
    port = int(os.environ.get('PORT', 5002))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    print(f"Starting Terraform Builder API on port {port}")
    print(f"Debug mode: {debug}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

# Made with Bob
