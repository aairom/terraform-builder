# Quick Start Guide - Terraform Builder

Get up and running with Terraform Builder in minutes!

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A modern web browser (Chrome, Firefox, Safari, or Edge)

## Installation

### Option 1: Using the Start Script (Recommended)

1. Navigate to the project directory:
```bash
cd terraform-builder
```

2. Run the start script:
```bash
./scripts/start.sh
```

The script will:
- Create a virtual environment
- Install all dependencies
- Start the Flask server

### Option 2: Manual Installation

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start the server:
```bash
python3 backend/app.py
```

## Stopping the Application

To stop the application and free port 5002:

```bash
./scripts/stop.sh
```

This script will:
- Find the process running on port 5002
- Kill the process gracefully
- Verify the port is free

## First Steps

### 1. Access the Application

Open your browser and navigate to:
```
http://localhost:5002
```

You should see the Terraform Builder interface with:
- **Title**: "🏗️ Terraform Builder"
- **Subtitle**: "Convert IBM (and other) Cloud Draw.io Diagrams to Terraform Code"
- **Two columns**: "Create in Draw.io" (left) and "Upload Diagram" (right)

### 2. Choose Your Workflow

**Option A: Create New Diagram**
1. Click **"Open Draw.io"** button in the left column
2. Draw.io opens in a new tab
3. Create your architecture diagram
4. Save as `.drawio` file
5. Return to Terraform Builder and upload the file

**Option B: Upload Existing Diagram**
1. In the right column, click the upload area or drag-and-drop
2. Select your `.drawio` or `.xml` file
3. The file will be loaded

### 3. Try the Example Diagram

1. Locate the example diagram at `_diagrams/d1.drawio`
2. Drag and drop it onto the upload area in the right column
3. The file name will appear once uploaded

### 4. Select Your Cloud Provider

Choose from 10 supported providers in the dropdown:
- 🔷 IBM Cloud (Default)
- ☁️ Microsoft Azure
- 🌐 Google Cloud
- 📦 Amazon Web Services
- ⎈ Kubernetes
- 🔧 Terraform Cloud
- 📊 Instana
- 🔐 HashiCorp Vault
- ⚡ Turbonomic
- 🔗 Other (Custom Provider)

### 5. Generate Terraform Code

1. Click the **"Generate Terraform Code"** button
2. Wait for processing (usually a few seconds)
3. The output section will appear with generated files

### 6. Explore the Generated Code

- Use the tabs to switch between `main.tf`, `variables.tf`, and `providers.tf`
- Click "Copy Code" to copy the current file to clipboard
- Click "Download All Files" to download all three files at once

### 7. Clear All (Reset)

- Click the "Clear All" button to reset the entire form
- This clears:
  - Uploaded diagram
  - Provider selection (resets to IBM Cloud)
  - Custom provider URL
  - Generated Terraform code
  - Output section

## Testing the Parser

Run the test script to verify everything works:

```bash
python3 scripts/test_parser.py
```

This will:
- Parse the example diagram
- Generate Terraform code
- Save output to the `output/` directory with a timestamp

## Using Custom Providers

### What is a Custom Provider?

The "Other" option allows you to use any Terraform provider available on GitHub, not just the predefined ones.

### How to Use Custom Providers

1. **Select "Other" from Provider Dropdown**
   - A custom provider URL input field will appear

2. **Enter GitHub Provider URL**
   - Format: `https://github.com/{organization}/terraform-provider-{name}`
   - Example: `https://github.com/IBM/terraform-provider-turbonomic`
   - Example: `https://github.com/hashicorp/terraform-provider-random`

3. **Generate Code**
   - Click "Generate Terraform Code"
   - The application automatically:
     - Extracts the provider name
     - Generates the correct source path
     - Creates appropriate provider configuration

4. **Review Generated Files**
   - `main.tf` includes the custom provider in required_providers block
   - `providers.tf` includes provider configuration with documentation link
   - `variables.tf` includes generic authentication variables

### Custom Provider Examples

```bash
# Turbonomic Provider
https://github.com/IBM/terraform-provider-turbonomic

# Random Provider
https://github.com/hashicorp/terraform-provider-random

# Datadog Provider
https://github.com/DataDog/terraform-provider-datadog

# Any provider following the naming convention:
# terraform-provider-{name}
```

## Creating Your Own Diagrams

### Step 1: Open Draw.io

Visit [https://app.diagrams.net/](https://app.diagrams.net/) or use the desktop application.

### Step 2: Add Cloud Provider Icons

1. Click on "More Shapes" (bottom left)
2. Search for your cloud provider (e.g., "IBM Cloud", "AWS", "Azure")
3. Enable the appropriate shape library

### Step 3: Design Your Architecture

Drag and drop cloud components:
- **IBM Cloud**: VPC, Watson services, Resource Groups
- **AWS**: EC2, S3, VPC, Lambda
- **Azure**: Virtual Networks, Storage, Compute
- **Google Cloud**: Compute Engine, Cloud Storage, VPC

### Step 4: Save and Upload

1. Save your diagram as `.drawio` or `.xml`
2. Upload to Terraform Builder
3. Select your target provider
4. Generate your Terraform code!

## Example Workflow

Here's a complete workflow from diagram to deployment:

```bash
# 1. Start the application
./scripts/start.sh

# 2. Open browser to http://localhost:5002

# 3. Upload your Draw.io diagram

# 4. Generate and download Terraform files

# 5. In a new terminal, navigate to your download location
cd ~/Downloads

# 6. Initialize Terraform
terraform init

# 7. Create a terraform.tfvars file with your credentials
cat > terraform.tfvars << EOF
ibmcloud_api_key = "your-api-key-here"
resource_group_id = "your-resource-group-id"
region = "us-south"
EOF

# 8. Review the plan
terraform plan

# 9. Apply the configuration
terraform apply
```

## Validating Generated Terraform Code

Before deploying, validate your generated Terraform code:

### Option 1: Python Validator (Recommended - No Terraform Required)

```bash
# Run the Python-based validator
python3 scripts/validate_terraform.py
```

This performs:
- ✅ Syntax checking (brackets, quotes)
- ✅ Resource block validation
- ✅ Variable definition checks
- ✅ Naming convention verification

### Option 2: Terraform CLI Validator (Requires Terraform Installation)

```bash
# Run the full Terraform validator
./scripts/validate_terraform.sh
```

This performs all Python checks plus:
- ✅ `terraform fmt` - formatting validation
- ✅ `terraform validate` - full syntax validation
- ✅ Provider configuration check

**Install Terraform:**
```bash
# macOS
brew install terraform

# Or download from
# https://www.terraform.io/downloads
```

### Validation Workflow

```bash
# 1. Generate Terraform code from your diagram
python3 scripts/test_parser.py

# 2. Validate the generated code
python3 scripts/validate_terraform.py

# 3. (Optional) Full validation if Terraform is installed
./scripts/validate_terraform.sh

# 4. Review and deploy
cd output/test_YYYYMMDD_HHMMSS/
terraform init
terraform plan
terraform apply
```

## Supported Providers and Components

### Predefined Providers

| Provider | Source | Version | Documentation |
|----------|--------|---------|---------------|
| IBM Cloud | IBM-Cloud/ibm | >= 1.60.0 | [Docs](https://registry.terraform.io/providers/IBM-Cloud/ibm/latest/docs) |
| Azure | hashicorp/azurerm | >= 3.0.0 | [Docs](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs) |
| Google Cloud | hashicorp/google | >= 5.0.0 | [Docs](https://registry.terraform.io/providers/hashicorp/google/latest/docs) |
| AWS | hashicorp/aws | >= 5.0.0 | [Docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) |
| Kubernetes | hashicorp/kubernetes | >= 2.0.0 | [Docs](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs) |
| Terraform Cloud | hashicorp/tfe | >= 0.50.0 | [Docs](https://registry.terraform.io/providers/hashicorp/tfe/latest/docs) |
| Instana | instana/instana | >= 3.0.0 | [Docs](https://registry.terraform.io/providers/instana/instana/latest/docs) |
| Vault | hashicorp/vault | >= 4.0.0 | [Docs](https://registry.terraform.io/providers/hashicorp/vault/latest/docs) |
| Turbonomic | IBM/turbonomic | >= 1.0.0 | [Docs](https://registry.terraform.io/providers/IBM/turbonomic/latest/docs) |

### Custom Providers

Any Terraform provider on GitHub with the naming convention:
- `terraform-provider-{name}`
- Automatically configured via GitHub URL

### IBM Cloud Components

Currently supported IBM Cloud resources:

| Component | Terraform Resource | Notes |
|-----------|-------------------|-------|
| VPC | `ibm_is_vpc` | Virtual Private Cloud |
| watsonx.ai | `ibm_resource_instance` | AI/ML service |
| watsonx Orchestrate | `ibm_resource_instance` | Automation service |
| watsonx.governance | `ibm_resource_instance` | Governance service |
| Resource Group | `ibm_resource_group` | Resource organization |

## Troubleshooting

### Port Already in Use

If port 5002 is already in use:

```bash
# Set a different port
export PORT=8080
python3 backend/app.py
```

Then access at `http://localhost:8080`

### Import Errors

If you see import errors:

```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Diagram Not Loading

If the diagram doesn't display:
1. Check that the file is a valid `.drawio` or `.xml` file
2. Try refreshing the diagram using the refresh button
3. Check the browser console for errors (F12)

### No Components Detected

If no components are detected:
1. Ensure you're using IBM Cloud shapes from the Draw.io library
2. Check that shapes are properly placed (not just in the palette)
3. Verify the diagram saved correctly

## Next Steps

- Read the [Architecture Documentation](Architecture.md) for technical details
- Check the [README](../README.md) for API documentation
- Explore the example diagram in `_diagrams/d1.drawio`
- Create your own IBM Cloud architectures!

## Getting Help

- Check the [README](../README.md) for detailed documentation
- Review the [Architecture](Architecture.md) document
- Open an issue in the repository
- Check the browser console for error messages

## Tips and Best Practices

1. **Name Your Components**: Give meaningful names to components in Draw.io for better Terraform resource names

2. **Start Simple**: Begin with a simple architecture and gradually add complexity

3. **Review Generated Code**: Always review and customize the generated Terraform code before deployment

4. **Use Version Control**: Store your Draw.io diagrams and Terraform code in Git

5. **Test in Development**: Test your Terraform configurations in a development environment first

6. **Keep Diagrams Updated**: Update your diagrams when you make infrastructure changes

## Common Use Cases

### Use Case 1: Quick Prototyping
Create a visual architecture diagram and instantly get deployable Terraform code for rapid prototyping.

### Use Case 2: Documentation
Maintain visual documentation that automatically generates infrastructure code.

### Use Case 3: Learning
Learn Terraform by seeing how visual components translate to code.

### Use Case 4: Team Collaboration
Share visual diagrams with non-technical stakeholders while maintaining code for deployment.

## What's Next?

Now that you're up and running, you can:
- Experiment with different IBM Cloud architectures
- Customize the generated Terraform code
- Deploy your infrastructure to IBM Cloud
- Share your diagrams with your team

Happy building! 🏗️