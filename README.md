# 🏗️ Terraform Builder

Convert IBM (and other) Cloud Draw.io diagrams to Terraform Infrastructure as Code automatically.

> **✨ New in v1.3.0**: Full multi-provider support! Generate provider-specific Terraform configurations for AWS, Google Cloud, Azure, and more from IBM Cloud diagrams. See [Multi-Provider Support Documentation](Docs/MULTI_PROVIDER_SUPPORT.md) for details.

> **🐛 Fixed in v1.3.1** (2026-04-28): Resolved critical provider contamination bug where non-IBM providers incorrectly generated IBM resources. All providers now work correctly without cross-provider contamination. See [Bug Fix Documentation](Docs/BUG_FIX_PROVIDER_CONTAMINATION.md) for details.

## Overview

Terraform Builder is a web-based application that parses IBM Cloud architecture diagrams created in Draw.io and automatically generates corresponding Terraform configuration files for multiple cloud providers. The application intelligently maps IBM Cloud diagram shapes to equivalent resources in AWS, Google Cloud, Azure, Kubernetes, and Terraform Cloud, streamlining the process of translating visual cloud architecture designs into deployable infrastructure code across different platforms.

## Features

- 📤 **Simple Upload Workflow**: Easy drag-and-drop file upload for Draw.io diagrams
- 📋 **Step-by-Step Instructions**: Clear guidance for creating IBM Cloud diagrams in Draw.io
- ☁️ **Multi-Cloud Provider Support**: Generate Terraform for IBM Cloud, Azure, Google Cloud, AWS, Kubernetes, and Terraform Cloud
- 🔍 **Automatic Component Detection**: Identifies cloud resources from diagrams
- 📝 **Terraform Code Generation**: Creates main.tf, variables.tf, and providers.tf files
- 👀 **Code Preview**: Tabbed interface to view all generated Terraform files
- 💾 **Export Functionality**: Download individual or all Terraform files
- 🎨 **Modern UI**: Clean, responsive interface with IBM Design System styling

## Supported Cloud Providers

The application supports multiple cloud providers with their official Terraform providers:

### IBM Cloud
- **Provider**: [IBM-Cloud/ibm](https://github.com/ibm-cloud/terraform-provider-ibm)
- **Resources**: VPC, Watson Services (watsonx.ai, watsonx Orchestrate, watsonx.governance), Resource Groups
- **Version**: >= 1.60.0

### Microsoft Azure
- **Provider**: [hashicorp/azurerm](https://github.com/hashicorp/terraform-provider-azurerm)
- **Resources**: Resource Groups, Virtual Networks, Compute, Storage
- **Version**: >= 3.0.0

### Google Cloud Platform
- **Provider**: [hashicorp/google](https://github.com/hashicorp/terraform-provider-google)
- **Resources**: Projects, VPC Networks, Compute Engine, Cloud Storage
- **Version**: >= 5.0.0

### Amazon Web Services
- **Provider**: [hashicorp/aws](https://github.com/hashicorp/terraform-provider-aws)
- **Resources**: VPC, EC2, S3, IAM
- **Version**: >= 5.0.0

### Kubernetes
- **Provider**: [hashicorp/kubernetes](https://github.com/hashicorp/terraform-provider-kubernetes)
- **Resources**: Deployments, Services, ConfigMaps, Namespaces
- **Version**: >= 2.0.0

### Terraform Cloud/Enterprise
- **Provider**: [hashicorp/tfe](https://github.com/hashicorp/terraform-provider-tfe)
- **Resources**: Workspaces, Organizations, Teams, Variables
- **Version**: >= 0.50.0

### Instana
- **Provider**: [instana/instana](https://github.com/instana/terraform-provider-instana)
- **Resources**: Application Configurations, Alerts, Custom Events, SLI Configs
- **Version**: >= 3.0.0

### HashiCorp Vault
- **Provider**: [hashicorp/vault](https://github.com/hashicorp/terraform-provider-vault)
- **Resources**: Secrets, Auth Backends, Policies, Mounts
- **Version**: >= 4.0.0

### Turbonomic
- **Provider**: [IBM/turbonomic](https://github.com/IBM/terraform-provider-turbonomic)
- **Resources**: Targets, Business Applications, Actions, Policies
- **Version**: >= 1.0.0

## Architecture

```mermaid
graph TB
    subgraph "Frontend"
        A[HTML/CSS/JS UI]
        B[Draw.io Viewer]
        C[Code Editor]
    end
    
    subgraph "Backend - Python Flask"
        D[Flask API]
        E[Draw.io Parser]
        F[Terraform Generator]
    end
    
    subgraph "Data Flow"
        G[Draw.io XML]
        H[Parsed Components]
        I[Terraform Files]
    end
    
    A -->|Upload| D
    D --> E
    E -->|Parse| G
    G --> H
    H --> F
    F --> I
    I -->|Display| C
    G -->|Render| B
    
    style A fill:#0f62fe,color:#fff
    style D fill:#24a148,color:#fff
    style E fill:#8a3ffc,color:#fff
    style F fill:#8a3ffc,color:#fff
```

## Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Parser
    participant Generator
    
    User->>Frontend: Upload Draw.io file
    Frontend->>API: POST /api/parse-and-generate
    API->>Parser: Parse XML content
    Parser->>Parser: Extract IBM Cloud components
    Parser-->>API: Return components list
    API->>Generator: Generate Terraform code
    Generator->>Generator: Create main.tf
    Generator->>Generator: Create variables.tf
    Generator->>Generator: Create providers.tf
    Generator-->>API: Return Terraform files
    API-->>Frontend: Return components + Terraform
    Frontend->>User: Display diagram + code
    User->>Frontend: Download files
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd terraform-builder
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Start the application:
```bash
# Option 1: Direct Python
python backend/app.py

# Option 2: Using start script
./scripts/start.sh
```

4. Open your browser and navigate to:
```
http://localhost:5002
```

5. Stop the application:
```bash
./scripts/stop.sh
```
## Usage

### Basic Workflow

1. **Start the Application**:
   ```bash
   ./scripts/start.sh
   ```

2. **Open the Web Interface**:
   - Navigate to `http://localhost:5002` in your browser

3. **Upload a Draw.io Diagram**:
   - Click the upload area or drag and drop your `.drawio` file
   - The diagram should contain cloud architecture components

4. **Select Provider**:
   - Choose your target cloud provider from the dropdown menu
   - Default is IBM Cloud
   - For custom providers, select "Other" and enter a GitHub URL

5. **Generate Terraform Code**:
   - Click "Generate Terraform Code"
   - The application will parse your diagram and generate three files:
     - `main.tf` - Main Terraform configuration
     - `variables.tf` - Variable definitions
     - `providers.tf` - Provider configuration

6. **Download or Copy**:
   - Use the tabs to view different files
   - Click "Copy Code" to copy the current file
   - Click "Download All Files" to download all three files

7. **Clear All** (Optional):
   - Click the "Clear All" button to reset the entire form
   - This will:
     - Clear the uploaded diagram
     - Reset provider selection to IBM Cloud
     - Hide custom provider URL input
     - Clear all generated Terraform code
     - Hide the output section
     - Reset to initial state

### Using Custom Providers

The application supports any Terraform provider via the "Other" option:

1. **Select "Other" from Provider Dropdown**:
   - A custom provider URL input field will appear

2. **Enter GitHub Provider URL**:
   - Format: `https://github.com/{organization}/terraform-provider-{name}`
   - Example: `https://github.com/IBM/terraform-provider-turbonomic`
   - Example: `https://github.com/hashicorp/terraform-provider-random`

3. **Automatic Configuration**:
   - The application automatically extracts:
     - Provider name (e.g., "turbonomic" from "terraform-provider-turbonomic")
     - Source path (e.g., "IBM/turbonomic")
     - Documentation URL
   - Generates appropriate Terraform configuration

4. **Generated Files**:
   - `main.tf` includes the custom provider in required_providers block
   - `providers.tf` includes provider configuration with documentation link
   - `variables.tf` includes generic authentication variables


## Docker Deployment

### Build Docker Image

```bash
docker build -t terraform-builder:latest .
```

### Run with Docker

```bash
docker run -d \
  --name terraform-builder \
  -p 5002:5002 \
  terraform-builder:latest
```

### Docker Compose (Optional)

Create a `docker-compose.yml`:

```yaml
version: '3.8'
services:
  terraform-builder:
    build: .
    ports:
      - "5002:5002"
    environment:
      - PORT=5002
      - DEBUG=False
    volumes:
      - ./output:/app/output
```

Run with:
```bash
docker-compose up -d
```

## Kubernetes Deployment

For production deployments on Kubernetes, see the [k8s/README.md](k8s/README.md) for detailed instructions.

### Quick Start

```bash
# Build and tag the image
docker build -t terraform-builder:latest .

# Apply Kubernetes manifests
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml

# Check deployment status
kubectl get pods -l app=terraform-builder

# Access the application
kubectl port-forward service/terraform-builder 8080:80
```

Visit `http://localhost:8080` to access the application.

## Usage

### Two Ways to Work with Diagrams

The application provides two convenient workflows:

#### Option 1: Create in Draw.io (External Editor)

1. Open the Terraform Builder application at `http://localhost:5002`
2. In the left column, click **"Open Draw.io"** button
3. Draw.io will open in a new browser tab
4. Create your cloud architecture diagram:
   - Click "More Shapes" → Search for "IBM" → Enable the IBM Cloud library
   - Drag and drop cloud components onto the canvas
   - Connect components to show relationships
5. Save your diagram as a `.drawio` file (File → Save As)
6. Return to Terraform Builder and upload your saved diagram

#### Option 2: Upload Existing Diagram

1. Open the Terraform Builder application at `http://localhost:5002`
2. In the right column, click the upload area or drag-and-drop your `.drawio` or `.xml` file
3. The diagram will be loaded and ready for processing

### Generate Terraform Code

After uploading your diagram (using either method):

1. **Select your cloud provider** from the dropdown:
   - IBM Cloud, Azure, Google Cloud, AWS, Kubernetes, Terraform Cloud
   - Instana, HashiCorp Vault, Turbonomic
   - Or select "Other" to use a custom provider (see Custom Providers section)

2. **Click "Generate Terraform Code"**
   - The application will parse your diagram
   - Terraform files will be generated automatically

3. **Review the generated code**:
   - Use tabs to switch between `main.tf`, `variables.tf`, and `providers.tf`
   - Click "Copy Code" to copy the current file to clipboard
   - Click "Download All Files" to download all three files at once

4. **Deploy your infrastructure**:

```bash
# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the configuration
terraform apply
```

## Project Structure

```
terraform-builder/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── drawio_parser.py       # Draw.io XML parser
│   └── terraform_generator.py # Terraform code generator
├── frontend/
│   ├── index.html            # Main UI
│   ├── styles.css            # Styling
│   └── app.js                # Frontend logic
├── k8s/
│   ├── deployment.yaml       # Kubernetes deployment and service
│   ├── configmap.yaml        # Application configuration
│   └── README.md             # Kubernetes deployment guide
├── Docs/
│   └── Architecture.md       # Detailed architecture documentation
├── scripts/                  # Utility scripts
├── _diagrams/                # Example diagrams
├── _images/                  # Project images
├── _sources/                 # Source references
├── Dockerfile                # Docker image definition
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## API Endpoints

### `POST /api/parse`
Parse a Draw.io diagram and return detected components.

**Request:**
- File upload or JSON with `content` field

**Response:**
```json
{
  "success": true,
  "components": [...],
  "connections": [...],
  "summary": {...}
}
```

### `POST /api/generate`
Generate Terraform code from components.

**Request:**
```json
{
  "components": [...]
}
```

**Response:**
```json
{
  "success": true,
  "files": {
    "main.tf": "...",
    "variables.tf": "...",
    "providers.tf": "..."
  }
}
```

### `POST /api/parse-and-generate`
Parse diagram and generate Terraform in one step.

**Request:**
- File upload or JSON with `content` field

**Response:**
```json
{
  "success": true,
  "components": [...],
  "terraform": {
    "main.tf": "...",
    "variables.tf": "...",
    "providers.tf": "..."
  }
}
```

## Configuration

### Environment Variables

- `PORT`: Server port (default: 5002)
- `DEBUG`: Enable debug mode (default: True)

### Customization

To add support for additional IBM Cloud resources:

1. Update `IBM_CLOUD_SHAPES` in `backend/drawio_parser.py`
2. Add resource generation logic in `backend/terraform_generator.py`
3. Test with sample diagrams

## Terraform Validation

The project includes two validation tools to ensure generated Terraform code is syntactically correct:

### Python Validator (No Terraform Required)

Performs basic syntax and structure validation without requiring Terraform CLI:

```bash
python3 scripts/validate_terraform.py
```

**Checks performed:**
- ✅ Required files present (main.tf, variables.tf, providers.tf)
- ✅ Balanced brackets and quotes
- ✅ Resource block syntax
- ✅ Variable definitions
- ✅ Naming conventions (snake_case)

### Terraform CLI Validator (Requires Terraform)

Full validation using Terraform CLI (if installed):

```bash
./scripts/validate_terraform.sh
```

**Checks performed:**
- ✅ All Python validator checks
- ✅ `terraform fmt` - formatting validation
- ✅ `terraform validate` - full syntax validation
- ✅ Provider configuration check

**Install Terraform:**
- macOS: `brew install terraform`
- Linux: [terraform.io/downloads](https://www.terraform.io/downloads)

## Example

An example Draw.io diagram is provided in `_diagrams/d1.drawio` showing:
- IBM Cloud environment
- VPC configuration
- Watson services (watsonx.ai, watsonx Orchestrate, watsonx.governance)

## References

- [Terraform IBM Provider](https://github.com/ibm-cloud/terraform-provider-ibm)
- [Terraform IBM Modules](https://registry.terraform.io/namespaces/terraform-ibm-modules)
- [IBM Cloud Architecture Icons](https://github.com/IBM-Cloud/architecture-icons)
- [Draw.io](https://www.drawio.com/)
- [IBM Cloud Documentation](https://cloud.ibm.com/docs)

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions, please open an issue in the repository.

---

**Note**: This tool generates basic Terraform configurations. Always review and customize the generated code according to your specific requirements and security policies before deploying to production.