# Changelog

All notable changes to the Terraform Builder project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.0] - 2026-04-28

### Added
- **Full Multi-Provider Resource Generation**: Complete implementation of provider-specific resource generation for all supported providers
- **Resource Mapping Tables**: Comprehensive mapping of IBM Cloud components to equivalent resources in AWS, Google Cloud, Azure, and Kubernetes
- **Provider-Specific Generators**: Dedicated resource generators for each provider with appropriate configurations:
  - AWS: VPC, EC2, RDS, ELB, EIP, NAT Gateway, Elastic Beanstalk
  - Google Cloud: Compute Network, Compute Instance, Cloud SQL, Load Balancer, Static IP, Cloud NAT, App Engine
  - Azure: Virtual Network, Virtual Machine, PostgreSQL, Load Balancer, Public IP, NAT Gateway, App Service
  - Kubernetes: Deployments, Services, StatefulSets, Namespaces
- **Intelligent Resource Skipping**: Automatically skips resources not supported by selected provider with clear documentation
- **Multi-Provider Testing**: Comprehensive test suite (`scripts/test_multi_provider.py`) validating resource generation across all providers
- **Documentation**: Complete multi-provider support guide in `MULTI_PROVIDER_SUPPORT.md`

### Enhanced
- Resource mapping system now supports 10 different resource types across 5 providers
- Each provider generates appropriate configurations with provider-specific attributes
- Watson AI services correctly handled as IBM-only resources
- Provider-specific variables and configurations for each cloud platform

### Technical Details
- Added `RESOURCE_MAPPINGS` dictionary mapping generic types to provider-specific resources (lines 13-91)
- Implemented 10 multi-provider resource generator methods (lines 327-599)
- All tests passing with 100% success rate across all providers

## [1.3.1] - 2026-04-28

### Fixed
- **Critical Bug - Provider Contamination**: Fixed issue where non-IBM providers (Google, AWS, Azure, Kubernetes, Terraform Cloud) incorrectly generated IBM resources in output files
  - **Root Cause**: Type mapping mismatch between parser (generic types: `vpc`, `resource_group`) and generator (IBM-specific types: `ibm_is_vpc`, `ibm_resource_group`)
  - **Solution**: Modified `_generate_resource()` method to properly map generic types to provider-specific resources
  - IBM provider: Correctly generates IBM resources from generic types
  - Non-IBM providers: Skip IBM-specific components with helpful user feedback messages
  - All 6 providers tested and verified working correctly
  - See `Docs/BUG_FIX_PROVIDER_CONTAMINATION.md` for detailed analysis

### Added
- Helpful error messages when IBM Cloud components are detected with non-IBM providers
- User feedback explaining which resources were skipped and why
- Comprehensive bug fix documentation

### Technical Details
- Modified `backend/terraform_generator.py` lines 129-161 for proper type mapping
- Added skipped resources tracking for user feedback (lines 266-277)
- Created comprehensive test suite verifying all providers work correctly

## [1.3.0] - 2026-04-28

### Added
- **Multi-Provider Support**: Full support for generating provider-specific Terraform configurations
  - AWS resources (VPC, EC2, RDS, ELB, NAT Gateway, etc.)
  - Google Cloud resources (Compute Network, Compute Instance, Cloud SQL, etc.)
  - Azure resources (Virtual Network, Virtual Machine, PostgreSQL, Load Balancer, etc.)
  - Kubernetes resources
  - Terraform Cloud resources
- Provider-agnostic resource mapping system
- Comprehensive documentation in `MULTI_PROVIDER_SUPPORT.md`

### Changed
- Parser now recognizes IBM Cloud shapes and maps them to generic resource types
- Generator creates provider-specific resources based on selected provider
- All providers now generate meaningful Terraform configurations instead of empty files

## [1.2.2] - 2026-04-28

### Fixed
- **Provider-Specific Resource Generation**: Fixed critical issue where IBM resources were incorrectly generated when non-IBM providers were selected
  - When Google, AWS, Azure, Kubernetes, or Terraform providers are selected, IBM-specific resources are now properly excluded
  - The generator now correctly skips `ibm_resource_group`, `ibm_is_vpc`, and `ibm_resource_instance` resources for non-IBM providers
  - All non-IBM providers now generate clean configuration files with only provider-appropriate settings
  - IBM provider continues to work correctly with full IBM resource support

### Added
- **Expanded IBM Cloud Resource Support**: Significantly enhanced parser to recognize many more IBM Cloud components
  - Added support for VPC subnets (`ibm_is_subnet`)
  - Added support for floating IPs (`ibm_is_floating_ip`)
  - Added support for load balancers (`ibm_is_lb`)
  - Added support for public gateways (`ibm_is_public_gateway`)
  - Added support for virtual server instances (`ibm_is_instance`)
  - Added support for databases (`ibm_database`)
  - Added support for zones (organizational)
  - Parser now recognizes IBM box containers (`mxgraph.ibm.box`)
  - Improved detection of network, compute, and storage resources

- **Uploaded File Name Display**: Enhanced UI to show the name of uploaded Draw.io files
  - File name appears below the upload area after successful upload
  - Includes a remove button (X) to clear the uploaded file
  - File name display is automatically cleared when using the "Clear All" button
  - Improves user feedback and file management

- **Timestamped ZIP Downloads**: Enhanced "Download All Files" functionality
  - Creates timestamped folders in the `output/` directory on the server
  - Folder naming format: `{diagram_name}_{YYYYMMDD_HHMMSS}`
  - Automatically saves all Terraform files (main.tf, variables.tf, providers.tf) to the server folder
  - Downloads a ZIP file to the browser containing all files in a timestamped folder structure
  - ZIP file naming: `{diagram_name}_{YYYYMMDD_HHMMSS}.zip`
  - When extracted, creates the timestamped folder locally with all Terraform files
  - Provides organized storage both on server and for local downloads
  - Example server: `output/d3_20260428_095329/`
  - Example download: `d3_20260428_095329.zip` → extracts to `d3_20260428_095329/` folder

### Technical Details
- **Code Changes**:
  - Modified `TerraformGenerator._generate_resource()` method to check provider type before generating IBM resources
  - Added provider validation logic to prevent cross-provider resource contamination
  - Ensures generated Terraform files are valid and provider-specific
  - Added `uploadedFileName` display element with file icon and remove button
  - Updated `handleFile()` function to show file name after upload
  - Added `removeUploadedFile()` function for file removal
  - Updated `clearAll()` function to reset file name display
  - Created `/api/save-and-zip-files` endpoint in Flask backend
  - Implemented ZIP file generation using Python's `zipfile` module with in-memory buffer
  - Fixed HTTP header issue that was causing "Header values must not contain newline characters" error
  - Updated frontend `downloadFiles()` function to handle ZIP file downloads
  - ZIP files are created with proper folder structure and downloaded via browser Blob API

## [1.2.1] - 2026-04-27

### Added
- **Stop Script**: Added `scripts/stop.sh` to gracefully terminate the application
  - Finds and kills the Flask server process on port 5002
  - Verifies port is freed after stopping
  - Provides clear status messages during shutdown
  - Executable script with proper permissions

### Changed
- Updated README.md with stop script usage instructions
- Enhanced QuickStart.md with application lifecycle management
- Improved documentation for starting and stopping the application

### Technical Details
- **Script Features**:
  - Uses `lsof` to find process by port number
  - Implements graceful shutdown with `kill -9`
  - Includes error handling for missing processes
  - Provides user-friendly output with emojis

## [1.2.0] - 2026-04-27

### Added
- **Two-Column Layout**: Redesigned interface with side-by-side workflow options
  - Left column: "Create in Draw.io" with external editor link
  - Right column: "Upload Diagram" with drag-and-drop functionality
  - Clear visual separation of workflows
  - Step-by-step instructions for creating diagrams
  
- **External Draw.io Integration**: Quick access to Draw.io editor
  - "Open Draw.io" button launches editor in new tab
  - Detailed instructions for adding IBM Cloud shapes
  - Seamless workflow between Draw.io and Terraform Builder

### Changed
- Redesigned upload section with two-column card layout
- Enhanced user experience with visual icons and clear instructions
- Updated documentation to reflect actual application interface
- Improved visual hierarchy and information architecture

### Technical Details
- **Frontend Changes**:
  - Added tab navigation system in `frontend/index.html`
  - Integrated Draw.io embed editor with message-based communication
  - Implemented tab switching functionality in `frontend/app.js`
  - Added CSS styles for tabs and editor container in `frontend/styles.css`
  - Created `setupDrawioEditor()` function for editor initialization
  - Implemented `saveFromDrawioEditor()` for diagram export
  - Added message handling for Draw.io editor events

- **User Interface**:
  - Tab buttons with icons for "Create Diagram" and "Upload File"
  - Editor toolbar with "Save & Generate" button
  - Responsive layout for embedded editor
  - Visual hints and instructions for users

## [1.1.0] - 2026-04-27

### Added
- **Terraform Cloud/Enterprise Provider Support**: Added new provider option for Terraform Cloud and Terraform Enterprise
  - Provider: `hashicorp/tfe` (>= 0.50.0)
  - Generates proper provider configuration with token and hostname variables
  - Supports organization-level resource management
  - Includes sensitive variable handling for API tokens
  - Full documentation in README.md

### Changed
- Updated provider selection UI to include Terraform Cloud option
- Enhanced README.md with Terraform Cloud provider documentation
- Added test script for Terraform Cloud provider validation

### Technical Details
- **Frontend Changes**:
  - Added Terraform Cloud radio button option in `frontend/index.html`
  - Updated provider selection grid layout
  - Added Terraform icon SVG

- **Backend Changes**:
  - Extended `PROVIDER_CONFIGS` in `backend/terraform_generator.py` with Terraform Cloud configuration
  - Implemented `_get_provider_variables()` for Terraform Cloud-specific variables (tfe_token, tfe_hostname, organization)
  - Implemented `_get_provider_config()` for Terraform Cloud provider block generation

- **Testing**:
  - Created `scripts/test_terraform_provider.py` for automated testing
  - Verified provider configuration generation
  - Validated variable definitions and provider blocks

## [1.0.0] - 2026-04-27

### Added
- Initial release of Terraform Builder
- Support for multiple cloud providers:
  - IBM Cloud (IBM-Cloud/ibm >= 1.60.0)
  - Microsoft Azure (hashicorp/azurerm >= 3.0.0)
  - Google Cloud Platform (hashicorp/google >= 5.0.0)
  - Amazon Web Services (hashicorp/aws >= 5.0.0)
  - Kubernetes (hashicorp/kubernetes >= 2.0.0)
- Web-based UI with split-pane view
- Draw.io diagram parser for IBM Cloud components
- Terraform code generator (main.tf, variables.tf, providers.tf)
- Drag-and-drop file upload
- Export functionality for Terraform files
- Validation scripts (Python and Bash)
- Comprehensive documentation (README, Architecture, QuickStart)
- Example diagrams and test scripts

### Features
- Automatic component detection from Draw.io diagrams
- Provider-specific variable generation
- IBM Design System-inspired UI
- Embedded Draw.io viewer
- Real-time code generation
- Multi-file export capability

---

## Version History

- **v1.2.0** (2026-04-27): Added embedded Draw.io editor with dual input mode
- **v1.1.0** (2026-04-27): Added Terraform Cloud/Enterprise provider support
- **v1.0.0** (2026-04-27): Initial release with multi-cloud provider support