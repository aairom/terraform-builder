## Project Development Rule

When working with projects:

1. **Reference Guide**: Always check the links provided here to access the source code repositories for implementation:
   - Terraform IBM Privder: https://github.com/ibm-cloud/terraform-provider-ibm
   - Terraform IBM Modules: https://registry.terraform.io/namespaces/terraform-ibm-modules
   - Terraform IBM Provider Documentation: https://github.com/terraform-ibm-modules/documentation
   - Terraform IBM Landing Zone: https://github.com/terraform-ibm-modules/terraform-ibm-landing-zone
   - IBM Registry on Terraform: https://registry.terraform.io/providers/IBM-Cloud/ibm/latest/docs
   - Draw.io MCP: https://github.com/jgraph/drawio-mcp
   - Draw.io: https://github.com/jgraph/drawio-desktop
   - Draw.io Cloud Shape Library: https://www.drawio.com/blog/ibm-technical-diagrams
   - Draw.io Draw.io Architecture Icons: https://github.com/IBM-Cloud/architecture-icons/tree/main/drawio
   - Draw.io Tools: https://github.com/jgraph/drawio-tools
2. **Project Structure**: Follow these conventions:
   - The documents of the project should be created in "Docs" folder except readme.md
   - Always provide a Mermaid flow architecture for the project in the "Architecture.md" file
   - All the BASH scripts if needed, should be written in "scripts" folder
   - All the input documents are to be found in "input" folder
   - All the output documents which are asked to be provided should be writen in timestamped format in "output" folder
   - The result documents should be written in "output" folder, if the "output" folder does not exist, it should be created
   - Always provide README.md with architecture + workflow diagrams as described
   - Always provide a ".gitignore" file which filters/ignores any ".env" files or any folders whichs' names start with "_" (underscore) to be pushed to GitHub (e.g.: _sources/, _images/, _docs/... )
3. **Key Patterns**:
   - Always test the functionnality of the code you provide 
   - When you make updates/enhancements and/or correct the bugs, update the existing documents and scripts, don't create new ones
4. **Misc**:
   - On a MacOS platform, don't use the port 5000, it is reserved for the "AirDrop" application