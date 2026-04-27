# Changelog

All notable changes to the Terraform Builder project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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