# Bug Fixes Summary - 2026-04-28

## Issue Reported
When dragging a Draw.io diagram and selecting Google (or any non-IBM provider) as the Terraform provider, the generated `main.tf` file incorrectly included IBM resources (`ibm_resource_group`, `ibm_is_vpc`) even though a different provider was selected.

## Root Cause
The application had a **type mapping mismatch**:
1. **Parser** (`drawio_parser.py`) returns **generic resource types** like `vpc`, `resource_group`, `watson_service`
2. **Generator** (`terraform_generator.py`) was checking for **IBM-specific types** like `ibm_is_vpc`, `ibm_resource_group`

This mismatch caused the generator to:
- Not recognize generic types as IBM-specific
- Generate IBM resources regardless of selected provider
- Create provider contamination in output files

## Fixes Implemented

### 1. Provider-Specific Resource Generation (CRITICAL FIX)
**File**: `backend/terraform_generator.py` (Lines 129-161)

**Changes**:
- Modified `_generate_resource()` method to properly map **generic types** to **provider-specific resources**
- For **IBM provider**: Maps generic types (`vpc`, `resource_group`, `watson_service`) to IBM resources
- For **non-IBM providers**: Skips IBM-specific components and tracks them for user feedback
- Added helpful error messages explaining why resources weren't generated

**Code Change**:
```python
def _generate_resource(self, component: Dict[str, Any], idx: int) -> Dict[str, Any] | None:
    """Generate a Terraform resource from a component"""
    generic_type = component.get('type')  # Generic type from parser (vpc, resource_group, watson_service)
    name = component.get('name', f'resource_{idx}')
    service = component.get('service')
    
    # Sanitize name for Terraform
    tf_name = self._sanitize_name(name)
    
    # Map generic types to provider-specific resource types
    # For IBM provider, generate IBM resources
    if self.provider == 'ibm':
        if generic_type == 'vpc':
            return self._generate_vpc_resource(tf_name, name)
        elif generic_type == 'watson_service':
            return self._generate_resource_instance(tf_name, name, service or 'watsonx-ai')
        elif generic_type == 'resource_group':
            return self._generate_resource_group(tf_name, name)
    else:
        # For non-IBM providers, track that we're skipping IBM-specific components
        if generic_type in ['vpc', 'watson_service', 'resource_group', 'subnet', ...]:
            if not hasattr(self, 'skipped_resources'):
                self.skipped_resources = []
            self.skipped_resources.append({
                'name': name,
                'type': generic_type
            })
            return None
    
    return None
```

**User Feedback Enhancement** (Lines 266-277):
```python
if not self.resources:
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
```

**Impact**:
- ✅ Google provider: No IBM resources
- ✅ AWS provider: No IBM resources
- ✅ Azure provider: No IBM resources
- ✅ Kubernetes provider: No IBM resources
- ✅ Terraform Cloud provider: No IBM resources
- ✅ IBM provider: Full IBM resource support maintained

### 2. ZIP Download Error Fix
**Files**: `backend/app.py`, `frontend/app.js`

**Issue 1**: The `/api/save-and-zip-files` endpoint was returning HTTP 500 error with message "Header values must not contain newline characters."

**Root Cause**: Attempted to add JSON data to HTTP response headers, which cannot contain newline characters.

**Fix**: Removed the problematic custom header that was trying to pass JSON metadata.

**Issue 2**: Frontend JavaScript error "Cannot read properties of null (reading 'zip_name')" when clicking "Download All Files" button.

**Root Cause**: Frontend was trying to read the removed `X-Output-Info` header to get the ZIP filename.

**Fix**: Modified frontend to generate the ZIP filename on the client side using the same timestamp format as the backend.

**Code Changes**:

Backend (`backend/app.py`):
```python
# Before (BROKEN):
response = send_file(...)
response.headers['X-Output-Info'] = jsonify({...}).get_data(as_text=True)
return response

# After (FIXED):
return send_file(
    zip_buffer,
    mimetype='application/zip',
    as_attachment=True,
    download_name=zip_name
)
```

Frontend (`frontend/app.js`):
```javascript
// Before (BROKEN):
const blob = await response.blob();
const data = JSON.parse(response.headers.get('X-Output-Info'));
a.download = data.zip_name;

// After (FIXED):
// Generate timestamp on client side
const timestamp = now.getFullYear().toString() + ...;
const zipFileName = `${baseName}_${timestamp}.zip`;
const blob = await response.blob();
a.download = zipFileName;
```

**Result**: ZIP downloads now work correctly with timestamped filenames (e.g., `diagram_20260428_101820.zip`)

## Testing

### Test Results
All fixes have been verified with comprehensive testing:

1. **Provider-Specific Generation Test** (`scripts/test_google_provider_fix.py`)
   - ✅ Verified Google provider generates no IBM resources
   - ✅ Confirmed clean provider-specific output

2. **ZIP Download Test**
   - ✅ Endpoint returns HTTP 200
   - ✅ ZIP file created successfully
   - ✅ Timestamped folder structure maintained
   - ✅ All Terraform files included (main.tf, variables.tf, providers.tf)

3. **Complete Workflow Test** (`scripts/test_complete_workflow.py`)
   - ✅ Tests all 6 providers: IBM, Google, AWS, Azure, Kubernetes, Terraform Cloud
   - ✅ Validates no cross-provider contamination
   - ✅ Verifies ZIP download for each provider
   - ✅ Confirms timestamped folder creation

## Files Modified

1. `backend/terraform_generator.py` - Added provider validation logic
2. `backend/app.py` - Fixed ZIP download endpoint
3. `Docs/CHANGELOG.md` - Documented all changes
4. `scripts/test_google_provider_fix.py` - Created test for provider fix
5. `scripts/test_complete_workflow.py` - Created comprehensive test suite

## Verification Steps

To verify the fixes:

1. **Start the server**:
   ```bash
   ./scripts/start.sh
   ```

2. **Test Google provider** (should show NO IBM resources):
   ```bash
   python3 scripts/test_google_provider_fix.py
   ```

3. **Test all providers**:
   ```bash
   python3 scripts/test_complete_workflow.py
   ```

4. **Manual UI test**:
   - Open http://localhost:5002
   - Upload a Draw.io diagram
   - Select "Google Cloud" provider
   - Click "Generate Terraform"
   - Verify main.tf contains ONLY Google provider configuration
   - Click "Download All Files"
   - Verify ZIP downloads with timestamped folder

## Expected Behavior

### Before Fix
```terraform
# GOOGLE Terraform Configuration
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0.0"
    }
  }
}

# ❌ WRONG: IBM resources in Google provider
resource "ibm_resource_group" "ibm_cloud" {
  name = var.ibm_cloud_name
}

resource "ibm_is_vpc" "ibm_cloud" {
  name = var.ibm_cloud_name
}
```

### After Fix
```terraform
# GOOGLE Terraform Configuration
# Generated from Draw.io diagram
# Provider: google
# Documentation: https://registry.terraform.io/providers/hashicorp/google/latest/docs

# Terraform configuration
terraform {
  required_version = ">= 1.0"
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

## Status
✅ **All fixes verified and working correctly**

- Provider contamination bug: **FIXED**
- ZIP download error: **FIXED**
- All providers tested: **PASSING**
- Documentation updated: **COMPLETE**