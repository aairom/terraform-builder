#!/usr/bin/env python3
"""
Terraform Syntax Validator (Python)
Validates Terraform files without requiring Terraform CLI
Performs basic syntax and structure checks
"""
import os
import re
import sys
from pathlib import Path


class TerraformValidator:
    """Validates Terraform configuration files"""
    
    def __init__(self, directory):
        self.directory = Path(directory)
        self.errors = []
        self.warnings = []
        self.info = []
    
    def validate(self):
        """Run all validation checks"""
        print("🔍 Terraform Syntax Validator (Python)")
        print("=" * 50)
        print(f"Validating: {self.directory}")
        print()
        
        # Check if directory exists
        if not self.directory.exists():
            print(f"❌ Error: Directory not found: {self.directory}")
            return False
        
        # Check required files
        self.check_required_files()
        
        # Validate each file
        for tf_file in ['main.tf', 'variables.tf', 'providers.tf']:
            file_path = self.directory / tf_file
            if file_path.exists():
                self.validate_file(file_path)
        
        # Print results
        self.print_results()
        
        return len(self.errors) == 0
    
    def check_required_files(self):
        """Check if all required files exist"""
        print("📋 Checking required files...")
        required_files = ['main.tf', 'variables.tf', 'providers.tf']
        
        for filename in required_files:
            file_path = self.directory / filename
            if file_path.exists():
                size = file_path.stat().st_size
                print(f"  ✓ {filename} ({size} bytes)")
                self.info.append(f"{filename} exists ({size} bytes)")
            else:
                print(f"  ❌ {filename} missing")
                self.errors.append(f"Required file missing: {filename}")
        print()
    
    def validate_file(self, file_path):
        """Validate a single Terraform file"""
        print(f"🔍 Validating {file_path.name}...")
        
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            # Check for basic syntax issues
            self.check_brackets(file_path.name, content)
            self.check_quotes(file_path.name, content)
            self.check_resource_blocks(file_path.name, content)
            self.check_variable_blocks(file_path.name, content)
            self.check_naming_conventions(file_path.name, content)
            
            print(f"  ✓ {file_path.name} syntax looks good")
            
        except Exception as e:
            self.errors.append(f"Error reading {file_path.name}: {str(e)}")
            print(f"  ❌ Error reading file: {str(e)}")
        
        print()
    
    def check_brackets(self, filename, content):
        """Check for balanced brackets"""
        open_braces = content.count('{')
        close_braces = content.count('}')
        
        if open_braces != close_braces:
            self.errors.append(
                f"{filename}: Unbalanced braces ({{ {open_braces}, }} {close_braces})"
            )
    
    def check_quotes(self, filename, content):
        """Check for balanced quotes"""
        # Remove escaped quotes
        content_no_escaped = content.replace('\\"', '')
        
        # Count quotes
        double_quotes = content_no_escaped.count('"')
        
        if double_quotes % 2 != 0:
            self.warnings.append(
                f"{filename}: Possibly unbalanced quotes"
            )
    
    def check_resource_blocks(self, filename, content):
        """Validate resource blocks"""
        if filename != 'main.tf':
            return
        
        # Find resource blocks
        resource_pattern = r'resource\s+"([^"]+)"\s+"([^"]+)"\s*\{'
        resources = re.findall(resource_pattern, content)
        
        if not resources:
            self.warnings.append(f"{filename}: No resources found")
            return
        
        print(f"  Found {len(resources)} resource(s):")
        for resource_type, resource_name in resources:
            print(f"    - {resource_type}.{resource_name}")
            
            # Check naming convention
            if not re.match(r'^[a-z][a-z0-9_]*$', resource_name):
                self.warnings.append(
                    f"{filename}: Resource name '{resource_name}' doesn't follow naming convention"
                )
    
    def check_variable_blocks(self, filename, content):
        """Validate variable blocks"""
        if filename != 'variables.tf':
            return
        
        # Find variable blocks
        variable_pattern = r'variable\s+"([^"]+)"\s*\{'
        variables = re.findall(variable_pattern, content)
        
        if not variables:
            self.warnings.append(f"{filename}: No variables found")
            return
        
        print(f"  Found {len(variables)} variable(s)")
        
        # Check for required attributes
        for var_name in variables:
            var_block_pattern = rf'variable\s+"{var_name}"\s*\{{([^}}]+)\}}'
            var_match = re.search(var_block_pattern, content, re.DOTALL)
            
            if var_match:
                var_content = var_match.group(1)
                
                # Check for description
                if 'description' not in var_content:
                    self.warnings.append(
                        f"{filename}: Variable '{var_name}' missing description"
                    )
                
                # Check for type
                if 'type' not in var_content:
                    self.warnings.append(
                        f"{filename}: Variable '{var_name}' missing type"
                    )
    
    def check_naming_conventions(self, filename, content):
        """Check naming conventions"""
        # Check for snake_case in resource and variable names
        names = re.findall(r'(?:resource|variable)\s+"[^"]+"\s+"([^"]+)"', content)
        
        for name in names:
            if not re.match(r'^[a-z][a-z0-9_]*$', name):
                self.warnings.append(
                    f"{filename}: Name '{name}' should use snake_case"
                )
    
    def print_results(self):
        """Print validation results"""
        print("=" * 50)
        print("📊 Validation Results")
        print("=" * 50)
        
        if self.errors:
            print(f"\n❌ Errors ({len(self.errors)}):")
            for error in self.errors:
                print(f"  • {error}")
        
        if self.warnings:
            print(f"\n⚠️  Warnings ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ All checks passed!")
            print("  • All required files present")
            print("  • Syntax is valid")
            print("  • Naming conventions followed")
        
        print("\n" + "=" * 50)
        
        if self.errors:
            print("❌ Validation failed - please fix errors above")
        elif self.warnings:
            print("⚠️  Validation passed with warnings")
        else:
            print("✅ Validation successful!")
        
        print("=" * 50)


def find_latest_output():
    """Find the most recent test output directory"""
    output_dir = Path('output')
    
    if not output_dir.exists():
        return None
    
    test_dirs = sorted(output_dir.glob('test_*'), key=lambda x: x.stat().st_mtime, reverse=True)
    
    return test_dirs[0] if test_dirs else None


def main():
    """Main validation function"""
    print("\n🏗️  Terraform Builder - Syntax Validator")
    print("=" * 50)
    print()
    
    # Find the latest output directory
    latest_output = find_latest_output()
    
    if not latest_output:
        print("❌ Error: No test output found")
        print("Please run: python3 scripts/test_parser.py")
        sys.exit(1)
    
    # Run validation
    validator = TerraformValidator(latest_output)
    success = validator.validate()
    
    if not success:
        sys.exit(1)
    
    print("\n💡 Next Steps:")
    print("  1. Review the generated Terraform files")
    print("  2. If you have Terraform installed, run: ./scripts/validate_terraform.sh")
    print("  3. Create terraform.tfvars with your credentials")
    print("  4. Run: terraform plan")
    print()


if __name__ == '__main__':
    main()

# Made with Bob
