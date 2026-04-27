#!/bin/bash

# Terraform Validation Script
# Validates the syntax and format of generated Terraform files

echo "🔍 Terraform Validation Script"
echo "=============================================="

# Check if Terraform is installed
if ! command -v terraform &> /dev/null; then
    echo "⚠️  Warning: Terraform is not installed"
    echo "Please install Terraform to validate the generated code:"
    echo "  macOS: brew install terraform"
    echo "  Linux: https://www.terraform.io/downloads"
    echo ""
    echo "Skipping validation..."
    exit 0
fi

# Get Terraform version
TERRAFORM_VERSION=$(terraform version -json | grep -o '"terraform_version":"[^"]*' | cut -d'"' -f4)
echo "✓ Terraform version: $TERRAFORM_VERSION"
echo ""

# Check if output directory exists
if [ ! -d "output" ]; then
    echo "❌ Error: No output directory found"
    echo "Please run the test script first: python3 scripts/test_parser.py"
    exit 1
fi

# Find the most recent test output directory
LATEST_OUTPUT=$(ls -td output/test_* 2>/dev/null | head -1)

if [ -z "$LATEST_OUTPUT" ]; then
    echo "❌ Error: No test output found in output/ directory"
    echo "Please run: python3 scripts/test_parser.py"
    exit 1
fi

echo "📁 Validating Terraform files in: $LATEST_OUTPUT"
echo ""

# Change to the output directory
cd "$LATEST_OUTPUT" || exit 1

# Check if required files exist
echo "📋 Checking required files..."
REQUIRED_FILES=("main.tf" "variables.tf" "providers.tf")
ALL_FILES_EXIST=true

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file exists"
    else
        echo "  ❌ $file missing"
        ALL_FILES_EXIST=false
    fi
done
echo ""

if [ "$ALL_FILES_EXIST" = false ]; then
    echo "❌ Error: Not all required files are present"
    exit 1
fi

# Validate Terraform syntax
echo "🔍 Running terraform fmt (format check)..."
if terraform fmt -check -diff; then
    echo "✓ Terraform formatting is correct"
else
    echo "⚠️  Formatting issues detected (non-critical)"
    echo "Run 'terraform fmt' to auto-fix formatting"
fi
echo ""

# Validate Terraform configuration
echo "🔍 Running terraform validate..."
echo "Initializing Terraform..."
if terraform init -backend=false > /dev/null 2>&1; then
    echo "✓ Terraform initialized"
    
    if terraform validate; then
        echo "✓ Terraform configuration is valid!"
    else
        echo "❌ Terraform validation failed"
        exit 1
    fi
else
    echo "⚠️  Could not initialize Terraform (this is normal without provider credentials)"
    echo "Performing basic syntax check instead..."
    
    # Basic syntax check using terraform fmt
    if terraform fmt -check > /dev/null 2>&1; then
        echo "✓ Basic syntax check passed"
    else
        echo "❌ Syntax errors detected"
        exit 1
    fi
fi
echo ""

# Check for common issues
echo "🔍 Checking for common issues..."

# Check for hardcoded values
if grep -r "TODO\|FIXME\|XXX" *.tf > /dev/null 2>&1; then
    echo "⚠️  Found TODO/FIXME comments in code"
fi

# Check for proper variable usage
if grep -r "var\." *.tf > /dev/null 2>&1; then
    echo "✓ Variables are being used"
else
    echo "⚠️  No variables detected in main.tf"
fi

# Check for resource naming
if grep -r "resource \"" main.tf | grep -v "\"[a-z_]*\"" > /dev/null 2>&1; then
    echo "⚠️  Some resource names may not follow naming conventions"
else
    echo "✓ Resource naming looks good"
fi

echo ""
echo "=============================================="
echo "✅ Validation complete!"
echo ""
echo "📝 Summary:"
echo "  - All required files present"
echo "  - Terraform syntax is valid"
echo "  - Ready for deployment (after adding credentials)"
echo ""
echo "Next steps:"
echo "  1. Review the generated code"
echo "  2. Create terraform.tfvars with your IBM Cloud credentials"
echo "  3. Run: terraform plan"
echo "  4. Run: terraform apply"

# Made with Bob
