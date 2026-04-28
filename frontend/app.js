// app.js
// Global variables
let currentDiagram = null;
let currentFileName = null;
let generatedCode = {
    main: '',
    variables: '',
    providers: ''
};

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const generateBtn = document.getElementById('generateBtn');
const outputSection = document.getElementById('outputSection');
const codeOutput = document.getElementById('codeOutput');
const copyBtn = document.getElementById('copyBtn');
const downloadBtn = document.getElementById('downloadBtn');
const clearBtn = document.getElementById('clearBtn');
const tabs = document.querySelectorAll('.tab');
const providerSelect = document.getElementById('providerSelect');
const customProviderSection = document.getElementById('customProviderSection');
const customProviderUrl = document.getElementById('customProviderUrl');
const uploadedFileName = document.getElementById('uploadedFileName');
const fileNameText = document.getElementById('fileNameText');
const removeFileBtn = document.getElementById('removeFileBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupUploadArea();
    setupTabs();
    setupButtons();
    setupProviderSelect();
    setupClearButton();
    setupRemoveFileButton();
});

// Setup upload area
function setupUploadArea() {
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#0f62fe';
        uploadArea.style.background = '#e8f4fd';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#d0d0d0';
        uploadArea.style.background = 'white';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#d0d0d0';
        uploadArea.style.background = 'white';
        
        const file = e.dataTransfer.files[0];
        if (file) {
            handleFile(file);
        }
    });
    
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            handleFile(file);
        }
    });
}

// Handle file upload
function handleFile(file) {
    if (!file.name.endsWith('.drawio') && !file.name.endsWith('.xml')) {
        showNotification('Please upload a .drawio or .xml file', 'error');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = (e) => {
        currentDiagram = e.target.result;
        currentFileName = file.name;
        generateBtn.disabled = false;
        
        // Show file name
        fileNameText.textContent = file.name;
        uploadedFileName.style.display = 'flex';
        
        showNotification(`File "${file.name}" loaded successfully!`, 'success');
    };
    reader.readAsText(file);
}

// Setup remove file button
function setupRemoveFileButton() {
    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        removeUploadedFile();
    });
}

// Remove uploaded file
function removeUploadedFile() {
    currentDiagram = null;
    currentFileName = null;
    fileInput.value = '';
    generateBtn.disabled = true;
    uploadedFileName.style.display = 'none';
    fileNameText.textContent = '';
    showNotification('File removed', 'info');
}

// Setup tabs
function setupTabs() {
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            
            const tabName = tab.dataset.tab;
            codeOutput.textContent = generatedCode[tabName] || '';
        });
    });
}

// Setup buttons
function setupButtons() {
    generateBtn.addEventListener('click', generateTerraform);
    copyBtn.addEventListener('click', copyCode);
    downloadBtn.addEventListener('click', downloadFiles);
}

// Setup provider select
function setupProviderSelect() {
    providerSelect.addEventListener('change', (e) => {
        if (e.target.value === 'other') {
            customProviderSection.style.display = 'block';
        } else {
            customProviderSection.style.display = 'none';
            customProviderUrl.value = ''; // Clear the input when hiding
        }
    });
}

// Setup clear button
function setupClearButton() {
    clearBtn.addEventListener('click', clearAll);
}

// Clear all function
function clearAll() {
    // Reset file input
    fileInput.value = '';
    currentDiagram = null;
    currentFileName = null;
    
    // Hide uploaded file name
    uploadedFileName.style.display = 'none';
    fileNameText.textContent = '';
    
    // Reset provider selection
    providerSelect.value = 'ibm';
    customProviderSection.style.display = 'none';
    customProviderUrl.value = '';
    
    // Disable generate button
    generateBtn.disabled = true;
    
    // Hide output section
    outputSection.style.display = 'none';
    
    // Clear generated code
    generatedCode = {
        main: '',
        variables: '',
        providers: ''
    };
    codeOutput.textContent = '';
    
    // Reset tabs to main.tf
    tabs.forEach(tab => tab.classList.remove('active'));
    tabs[0].classList.add('active');
    
    showNotification('All fields cleared', 'success');
}

// Generate Terraform code
async function generateTerraform() {
    if (!currentDiagram) {
        showNotification('Please upload a diagram first', 'error');
        return;
    }
    
    let provider = providerSelect.value;
    let customProviderUrlValue = null;
    
    // If "other" is selected, validate and use the custom URL
    if (provider === 'other') {
        customProviderUrlValue = customProviderUrl.value.trim();
        if (!customProviderUrlValue) {
            showNotification('Please enter a GitHub provider URL', 'error');
            return;
        }
        
        // Basic validation for GitHub URL format
        if (!customProviderUrlValue.match(/^https:\/\/github\.com\/[\w-]+\/terraform-provider-[\w-]+$/)) {
            showNotification('Invalid GitHub URL format. Expected: https://github.com/org/terraform-provider-name', 'error');
            return;
        }
    }
    
    generateBtn.disabled = true;
    generateBtn.innerHTML = `
        <svg class="btn-icon spinning" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        Generating...
    `;
    
    try {
        const requestBody = {
            content: currentDiagram,
            provider: provider
        };
        
        // Add custom provider URL if "other" is selected
        if (provider === 'other' && customProviderUrlValue) {
            requestBody.custom_provider_url = customProviderUrlValue;
        }
        
        const response = await fetch('http://localhost:5002/api/parse-and-generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to generate Terraform code');
        }
        
        const data = await response.json();
        
        // Debug logging
        console.log('[DEBUG] Response data:', data);
        console.log('[DEBUG] data.terraform:', data.terraform);
        
        // Check if terraform data exists
        if (!data.terraform || !data.terraform['main.tf']) {
            throw new Error('Invalid response: No Terraform code generated. Response: ' + JSON.stringify(data));
        }
        
        generatedCode = {
            main: data.terraform['main.tf'] || '# No main.tf generated',
            variables: data.terraform['variables.tf'] || '# No variables.tf generated',
            providers: data.terraform['providers.tf'] || '# No providers.tf generated'
        };
        
        // Show output section
        outputSection.style.display = 'block';
        outputSection.scrollIntoView({ behavior: 'smooth' });
        
        // Display main.tf by default
        codeOutput.textContent = generatedCode.main;
        
        // Show warning if IBM components detected with non-IBM provider
        if (data.warning) {
            showNotification(`⚠️ ${data.warning.message} ${data.warning.suggestion}`, 'warning', 6000);
        } else {
            showNotification('Terraform code generated successfully!', 'success');
        }
    } catch (error) {
        showNotification(error.message, 'error');
        console.error('[ERROR] Full error:', error);
        console.error('[ERROR] Error stack:', error.stack);
    } finally {
        generateBtn.disabled = false;
        generateBtn.innerHTML = `
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="16 18 22 12 16 6"></polyline>
                <polyline points="8 6 2 12 8 18"></polyline>
            </svg>
            Generate Terraform Code
        `;
    }
}

// Copy code to clipboard
function copyCode() {
    const code = codeOutput.textContent;
    navigator.clipboard.writeText(code).then(() => {
        const originalHTML = copyBtn.innerHTML;
        copyBtn.innerHTML = `
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"></polyline>
            </svg>
            Copied!
        `;
        setTimeout(() => {
            copyBtn.innerHTML = originalHTML;
        }, 2000);
    });
}

// Download all files
async function downloadFiles() {
    try {
        // Prepare files data
        const files = {
            'main.tf': generatedCode.main,
            'variables.tf': generatedCode.variables,
            'providers.tf': generatedCode.providers
        };
        
        // Get diagram name (use current file name or default)
        const diagramName = currentFileName || 'terraform-config';
        
        // Generate timestamp for filename
        const now = new Date();
        const timestamp = now.getFullYear().toString() +
                         (now.getMonth() + 1).toString().padStart(2, '0') +
                         now.getDate().toString().padStart(2, '0') + '_' +
                         now.getHours().toString().padStart(2, '0') +
                         now.getMinutes().toString().padStart(2, '0') +
                         now.getSeconds().toString().padStart(2, '0');
        
        // Remove file extension from diagram name
        const baseName = diagramName.replace(/\.(drawio|xml)$/, '');
        const zipFileName = `${baseName}_${timestamp}.zip`;
        
        // Call API to save files to timestamped folder and get ZIP
        const response = await fetch('http://localhost:5002/api/save-and-zip-files', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                files: files,
                diagram_name: diagramName
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to save files');
        }
        
        // Get the ZIP file as blob
        const blob = await response.blob();
        
        // Download the ZIP file
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = zipFileName;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        // Show success notification
        showNotification(`✅ Files downloaded as ${zipFileName}`, 'success');
    } catch (error) {
        console.error('Error saving files:', error);
        showNotification('❌ Error saving files: ' + error.message, 'error');
    }
}

// Show notification
function showNotification(message, type = 'info', duration = 3000) {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, duration);
}

// Made with Bob
