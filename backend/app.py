# app.py - Main Flask application for the Terraform Builder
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
        
        # Add warning if IBM components detected with non-IBM provider
        if provider != 'ibm' and hasattr(gen, 'skipped_resources') and gen.skipped_resources:
            response_data['warning'] = {
                'message': f'This diagram contains {len(gen.skipped_resources)} IBM Cloud-specific component(s) that were not generated for the {provider.upper()} provider.',
                'suggestion': 'Consider selecting "IBM Cloud" as the provider to generate these resources.',
                'skipped_count': len(gen.skipped_resources)
            }
        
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


@app.route('/api/save-files', methods=['POST'])
def save_files():
    """Save generated Terraform files to timestamped output folder"""
    try:
        from datetime import datetime
        import shutil
        
        data = request.json
        files = data.get('files', {})
        diagram_name = data.get('diagram_name', 'diagram')
        
        if not files:
            return jsonify({'error': 'No files provided'}), 400
        
        # Remove file extension from diagram name
        diagram_name = diagram_name.replace('.drawio', '').replace('.xml', '')
        
        # Create timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Create output directory structure
        output_base = 'output'
        output_dir = os.path.join(output_base, f"{diagram_name}_{timestamp}")
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Save each file
        saved_files = []
        for filename, content in files.items():
            file_path = os.path.join(output_dir, filename)
            with open(file_path, 'w') as f:
                f.write(content)
            saved_files.append(file_path)
        
        return jsonify({
            'success': True,
            'output_dir': output_dir,
            'files': saved_files,
            'message': f'Files saved to {output_dir}'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/save-and-zip-files', methods=['POST'])
def save_and_zip_files():
    """Save generated Terraform files to timestamped output folder and return as ZIP"""
    try:
        from datetime import datetime
        import shutil
        import zipfile
        from io import BytesIO
        from flask import send_file
        
        data = request.json
        files = data.get('files', {})
        diagram_name = data.get('diagram_name', 'diagram')
        
        if not files:
            return jsonify({'error': 'No files provided'}), 400
        
        # Remove file extension from diagram name
        diagram_name = diagram_name.replace('.drawio', '').replace('.xml', '')
        
        # Create timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        folder_name = f"{diagram_name}_{timestamp}"
        
        # Create output directory structure
        output_base = 'output'
        output_dir = os.path.join(output_base, folder_name)
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Save each file to disk
        for filename, content in files.items():
            file_path = os.path.join(output_dir, filename)
            with open(file_path, 'w') as f:
                f.write(content)
        
        # Create ZIP file in memory
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for filename, content in files.items():
                # Add files to ZIP with folder structure
                zip_file.writestr(f"{folder_name}/{filename}", content)
        
        zip_buffer.seek(0)
        zip_name = f"{folder_name}.zip"
        
        # Create response with ZIP file
        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name=zip_name
        )
    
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
