#!/usr/bin/env python3
"""
Test script for Terraform Builder
Tests the parser and generator with the example diagram
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from drawio_parser import DrawioParser
from terraform_generator import TerraformGenerator


def test_parser():
    """Test the Draw.io parser"""
    print("🧪 Testing Draw.io Parser")
    print("=" * 50)
    
    # Load the example diagram
    diagram_path = os.path.join(os.path.dirname(__file__), '..', '_diagrams', 'd1.drawio')
    
    if not os.path.exists(diagram_path):
        print(f"❌ Error: Example diagram not found at {diagram_path}")
        return False
    
    try:
        parser = DrawioParser()
        result = parser.parse_file(diagram_path)
        
        print(f"✓ Successfully parsed diagram")
        print(f"  Components found: {len(result['components'])}")
        print(f"  Connections found: {len(result['connections'])}")
        print()
        
        # Display components
        print("📊 Detected Components:")
        print("-" * 50)
        for idx, component in enumerate(result['components'], 1):
            print(f"{idx}. {component['name']}")
            print(f"   Type: {component['type']}")
            if component.get('service'):
                print(f"   Service: {component['service']}")
            print()
        
        # Display summary
        summary = parser.get_resource_summary()
        print("📈 Resource Summary:")
        print("-" * 50)
        for resource_type, count in summary.items():
            print(f"  {resource_type}: {count}")
        print()
        
        return result
        
    except Exception as e:
        print(f"❌ Error parsing diagram: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def test_generator(components):
    """Test the Terraform generator"""
    print("\n🔧 Testing Terraform Generator")
    print("=" * 50)
    
    try:
        generator = TerraformGenerator()
        terraform_files = generator.generate_from_components(components)
        
        print(f"✓ Successfully generated Terraform files")
        print(f"  Files created: {len(terraform_files)}")
        print()
        
        # Display file contents
        for filename, content in terraform_files.items():
            print(f"📝 {filename}")
            print("-" * 50)
            lines = content.split('\n')
            print(f"  Lines: {len(lines)}")
            print(f"  Size: {len(content)} bytes")
            print()
            
            # Show first few lines
            print("  Preview:")
            for line in lines[:10]:
                print(f"    {line}")
            if len(lines) > 10:
                print(f"    ... ({len(lines) - 10} more lines)")
            print()
        
        return terraform_files
        
    except Exception as e:
        print(f"❌ Error generating Terraform: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def save_output(terraform_files):
    """Save generated Terraform files to output directory"""
    print("\n💾 Saving Output Files")
    print("=" * 50)
    
    # Create output directory with timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output', f'test_{timestamp}')
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        for filename, content in terraform_files.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                f.write(content)
            print(f"✓ Saved: {filepath}")
        
        print(f"\n✓ All files saved to: {output_dir}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving files: {str(e)}")
        return False


def main():
    """Main test function"""
    print("\n🏗️  Terraform Builder - Test Suite")
    print("=" * 50)
    print()
    
    # Test parser
    result = test_parser()
    if not result:
        print("\n❌ Parser test failed")
        sys.exit(1)
    
    # Test generator
    terraform_files = test_generator(result['components'])
    if not terraform_files:
        print("\n❌ Generator test failed")
        sys.exit(1)
    
    # Save output
    if not save_output(terraform_files):
        print("\n⚠️  Warning: Failed to save output files")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed successfully!")
    print("=" * 50)


if __name__ == '__main__':
    main()

# Made with Bob
