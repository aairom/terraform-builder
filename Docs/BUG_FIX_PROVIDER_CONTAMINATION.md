# Bug Fix: Provider Contamination Issue

## Issue Description
When selecting non-IBM providers (Google, AWS, Azure, Kubernetes, Terraform Cloud) in the Terraform Builder application, the generated `main.tf` file incorrectly contained IBM Cloud resources alongside the selected provider configuration.

### Example of the Bug
```terraform
# GOOGLE Terraform Configuration
# Provider: google

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0.0"
    }
  }
}

# ❌ BUG: IBM resources appearing in Google provider output
resource "ibm_resource_group" "ibm_cloud" {
  name = var.ibm_cloud_name
}
```

## Root Cause
The application had a mismatch between:
1. **Parser output**: Returns generic resource types (`vpc`, `resource_group`, `watson_service`)
2. **Generator logic**: Was checking for IBM-specific types (`ibm_is_vpc`, `ibm_resource_group`)

This caused the generator to:
- Not recognize generic types as IBM-specific
- Generate IBM resources regardless of selected provider
- Create provider contamination in output files

## Solution
Modified `backend/terraform_generator.py` to properly map generic resource types to provider-specific implementations:

### Key Changes

1. **Generic Type Recognition** (Lines 129-161)
   ```python
   def _generate_resource(self, component: Dict[str, Any], idx: int) -> Dict[str, Any] | None:
       generic_type = component.get('type')  # vpc, resource_group, watson_service
       
       # Map generic types to provider-specific resources
       if self.provider == 'ibm':
           if generic_type == 'vpc':
               return self._generate_vpc_resource(tf_name, name)
           elif generic_type == 'watson_service':
               return self._generate_resource_instance(tf_name, name, service)
           elif generic_type == 'resource_group':
               return self._generate_resource_group(tf_name, name)
       else:
           # Skip IBM-specific components for non-IBM providers
           if generic_type in ['vpc', 'watson_service', 'resource_group', ...]:
               self.skipped_resources.append({'name': name, 'type': generic_type})
               return None
   ```

2. **Helpful User Feedback** (Lines 266-277)
   ```python
   if not self.resources:
       lines.append('# No resources generated.')
       if hasattr(self, 'skipped_resources') and self.skipped_resources:
           lines.append('# This diagram contains IBM Cloud-specific components')
           lines.append(f'# that are not supported by the {provider_name} provider.')
           lines.append('# Skipped IBM Cloud resources:')
           for skipped in self.skipped_resources:
               lines.append(f'#   - {skipped["name"]} ({skipped["type"]})')
   ```

## Test Results

### Before Fix
```
❌ IBM Provider:    Generated IBM resources ✓ (but duplicated)
❌ Google Provider: Generated IBM resources ✗ (contamination)
❌ AWS Provider:    Generated IBM resources ✗ (contamination)
❌ Azure Provider:  Generated IBM resources ✗ (contamination)
```

### After Fix
```
✅ IBM Provider:       Generates IBM resources correctly
✅ Google Provider:    No IBM resources, helpful message
✅ AWS Provider:       No IBM resources, helpful message
✅ Azure Provider:     No IBM resources, helpful message
✅ Kubernetes Provider: No IBM resources, helpful message
✅ Terraform Provider: No IBM resources, helpful message
```

## Example Output After Fix

### IBM Provider (Correct)
```terraform
# IBM Terraform Configuration
# Provider: ibm

terraform {
  required_providers {
    ibm = {
      source  = "IBM-Cloud/ibm"
      version = ">= 1.60.0"
    }
  }
}

resource "ibm_is_vpc" "vpc" {
  name = var.vpc_name
  resource_group = var.resource_group_id
  tags = var.tags
}
```

### Google Provider (Fixed)
```terraform
# GOOGLE Terraform Configuration
# Provider: google

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0.0"
    }
  }
}

# No resources generated.
# This diagram contains IBM Cloud-specific components that are not
# supported by the google provider.
#
# Skipped IBM Cloud resources:
#   - VPC (vpc)
#   - IBM Cloud (resource_group)
#
# To generate IBM Cloud resources, please select "IBM Cloud" as the provider.
```

## Impact
- ✅ Eliminates provider contamination across all providers
- ✅ Provides clear user feedback when IBM components are detected
- ✅ Maintains backward compatibility with IBM provider
- ✅ Improves user experience with helpful error messages

## Files Modified
- `backend/terraform_generator.py` - Core fix for resource generation logic

## Testing
Comprehensive testing performed across all 6 supported providers:
- IBM Cloud ✅
- AWS ✅
- Google Cloud ✅
- Azure ✅
- Kubernetes ✅
- Terraform Cloud ✅

## Date
2026-04-28