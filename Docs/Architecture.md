# Terraform Builder - Architecture Documentation

## System Architecture

The Terraform Builder application follows a client-server architecture with a clear separation between the frontend presentation layer and the backend processing logic.

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web Browser]
        subgraph "Frontend Components"
            HTML[HTML5 UI]
            CSS[CSS Styling]
            JS[JavaScript Logic]
        end
    end
    
    subgraph "Server Layer"
        subgraph "Flask Application"
            API[REST API Endpoints]
            CORS[CORS Middleware]
        end
        
        subgraph "Processing Modules"
            Parser[Draw.io Parser]
            Generator[Terraform Generator]
        end
    end
    
    subgraph "Data Layer"
        XML[Draw.io XML Files]
        TF[Terraform Files]
    end
    
    UI --> HTML
    UI --> CSS
    UI --> JS
    JS -->|HTTP/REST| API
    API --> CORS
    CORS --> Parser
    CORS --> Generator
    Parser -->|Read| XML
    Generator -->|Generate| TF
    
    style UI fill:#0f62fe,color:#fff
    style API fill:#24a148,color:#fff
    style Parser fill:#8a3ffc,color:#fff
    style Generator fill:#8a3ffc,color:#fff
```

## Component Details

### 1. Frontend Layer

#### 1.1 User Interface (index.html)
- **Purpose**: Provides the visual interface for user interaction
- **Key Features**:
  - File upload area with drag-and-drop support
  - Provider selection dropdown (10 options including custom)
  - Custom provider URL input field
  - Tabbed code viewer (main.tf, variables.tf, providers.tf)
  - Action buttons (Generate, Clear All, Copy, Download)
  - Responsive two-column layout

#### 1.2 Styling (styles.css)
- **Purpose**: Implements IBM Design System-inspired styling
- **Key Features**:
  - Responsive design for various screen sizes
  - Custom dropdown with emoji icons
  - Button groups with primary/secondary styling
  - Color scheme following IBM design guidelines
  - Syntax highlighting for Terraform code
  - Notification system styling

#### 1.3 Application Logic (app.js)
- **Purpose**: Handles client-side logic and API communication
- **Key Features**:
  - File handling and validation
  - Provider selection management
  - Custom provider URL validation
  - API communication with backend
  - Dynamic UI updates
  - State management for diagram and Terraform files
  - Clear All functionality
  - Export functionality (copy and download)

### 2. Backend Layer

#### 2.1 Flask API Server (app.py)
- **Purpose**: Provides REST API endpoints for the application
- **Endpoints**:
  - `GET /` - Serves the main application
  - `POST /api/parse` - Parses Draw.io diagrams
  - `POST /api/generate` - Generates Terraform code
  - `POST /api/parse-and-generate` - Combined operation
  - `GET /api/health` - Health check endpoint

#### 2.2 Draw.io Parser (drawio_parser.py)
- **Purpose**: Extracts IBM Cloud components from Draw.io XML
- **Key Classes**:
  - `DrawioParser`: Main parser class
- **Functionality**:
  - XML parsing using ElementTree
  - Component identification by shape patterns
  - Connection detection between components
  - Resource summary generation

#### 2.3 Terraform Generator (terraform_generator.py)
- **Purpose**: Generates Terraform configuration files
- **Key Classes**:
  - `TerraformGenerator`: Main generator class
- **Functionality**:
  - Resource configuration generation
  - Variable definition creation
  - Provider configuration setup
  - HCL formatting

## Data Flow

### Upload and Parse Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant API
    participant Parser
    participant Generator
    
    User->>Browser: Upload Draw.io file
    Browser->>Browser: Validate file type
    Browser->>API: POST /api/parse-and-generate
    API->>Parser: parse_content(xml)
    
    Parser->>Parser: Parse XML structure
    Parser->>Parser: Extract mxCell elements
    Parser->>Parser: Identify IBM Cloud shapes
    Parser->>Parser: Extract component metadata
    
    Parser-->>API: Return components & connections
    
    API->>Generator: generate_from_components()
    
    Generator->>Generator: Process each component
    Generator->>Generator: Generate resource blocks
    Generator->>Generator: Create variables
    Generator->>Generator: Format as HCL
    
    Generator-->>API: Return Terraform files
    API-->>Browser: JSON response
    Browser->>Browser: Display diagram
    Browser->>Browser: Display Terraform code
    Browser-->>User: Show results
```

### Component Processing Flow

```mermaid
flowchart TD
    A[Draw.io XML] --> B{Parse XML}
    B --> C[Extract mxCell Elements]
    C --> D{Check Shape Type}
    
    D -->|VPC| E[Generate ibm_is_vpc]
    D -->|Watson Service| F[Generate ibm_resource_instance]
    D -->|Resource Group| G[Generate ibm_resource_group]
    D -->|Unknown| H[Skip]
    
    E --> I[Add to Resources]
    F --> I
    G --> I
    
    I --> J[Generate Variables]
    J --> K[Format as HCL]
    K --> L[Create main.tf]
    K --> M[Create variables.tf]
    K --> N[Create providers.tf]
    
    L --> O[Return Files]
    M --> O
    N --> O
```

## Detailed Interaction Flows

### 1. Custom Provider Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Dropdown
    participant URLInput
    participant API
    participant Generator
    
    User->>UI: Select "Other" from dropdown
    UI->>Dropdown: onChange event
    Dropdown->>URLInput: Show custom URL input
    URLInput-->>User: Display input field
    
    User->>URLInput: Enter GitHub URL
    Note over URLInput: https://github.com/IBM/terraform-provider-turbonomic
    
    User->>UI: Click "Generate"
    UI->>UI: Validate URL format
    
    alt Valid URL
        UI->>API: POST with custom_provider_url
        API->>Generator: Parse GitHub URL
        Generator->>Generator: Extract org/provider name
        Generator->>Generator: Build provider config
        Generator-->>API: Return Terraform files
        API-->>UI: Success response
        UI-->>User: Display generated code
    else Invalid URL
        UI-->>User: Show error notification
    end
```

### 2. Clear All Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant State
    participant FileInput
    participant Dropdown
    participant Output
    
    User->>UI: Click "Clear All"
    UI->>FileInput: Reset file input
    FileInput->>FileInput: Clear value
    
    UI->>Dropdown: Reset to default
    Dropdown->>Dropdown: Set value to "ibm"
    
    UI->>State: Clear diagram data
    State->>State: currentDiagram = null
    
    UI->>State: Clear generated code
    State->>State: generatedCode = {}
    
    UI->>Output: Hide output section
    Output->>Output: display = none
    
    UI->>UI: Disable Generate button
    UI->>UI: Reset tabs to main.tf
    UI-->>User: Show "All fields cleared" notification
```

### 3. Multi-Provider Support Flow

```mermaid
flowchart TD
    A[User Selects Provider] --> B{Provider Type?}
    
    B -->|Predefined| C[Load from PROVIDER_CONFIGS]
    B -->|Custom| D[Parse GitHub URL]
    
    C --> E[Get Provider Config]
    D --> F[Extract Provider Info]
    
    E --> G{Provider Name}
    F --> G
    
    G -->|IBM| H[IBM-specific variables]
    G -->|Azure| I[Azure-specific variables]
    G -->|AWS| J[AWS-specific variables]
    G -->|Google| K[Google-specific variables]
    G -->|Kubernetes| L[K8s-specific variables]
    G -->|Terraform| M[TFE-specific variables]
    G -->|Instana| N[Instana-specific variables]
    G -->|Vault| O[Vault-specific variables]
    G -->|Turbonomic| P[Turbonomic-specific variables]
    G -->|Custom| Q[Generic variables]
    
    H --> R[Generate Terraform Files]
    I --> R
    J --> R
    K --> R
    L --> R
    M --> R
    N --> R
    O --> R
    P --> R
    Q --> R
    
    R --> S[main.tf]
    R --> T[variables.tf]
    R --> U[providers.tf]
```

### 4. File Generation Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        A[Draw.io XML] --> B[XML Parser]
        B --> C[Extract mxCell]
        C --> D[Identify Shapes]
    end
    
    subgraph "Component Analysis"
        D --> E{Shape Type}
        E -->|VPC| F[VPC Config]
        E -->|Watson| G[Service Config]
        E -->|Resource Group| H[RG Config]
    end
    
    subgraph "Code Generation"
        F --> I[Resource Blocks]
        G --> I
        H --> I
        I --> J[Variable Definitions]
        J --> K[Provider Setup]
    end
    
    subgraph "Output Files"
        K --> L[main.tf]
        K --> M[variables.tf]
        K --> N[providers.tf]
    end
    
    style A fill:#e8f4fd
    style L fill:#d4edda
    style M fill:#d4edda
    style N fill:#d4edda
```

### 5. State Management Flow

```mermaid
stateDiagram-v2
    [*] --> Initial: Page Load
    
    Initial --> FileSelected: Upload File
    FileSelected --> Generating: Click Generate
    Generating --> CodeDisplayed: Success
    Generating --> Error: Failure
    
    CodeDisplayed --> FileSelected: Upload New File
    CodeDisplayed --> Initial: Clear All
    Error --> FileSelected: Try Again
    Error --> Initial: Clear All
    
    state FileSelected {
        [*] --> ValidFile
        ValidFile --> ProviderSelected: Select Provider
        ProviderSelected --> CustomURL: Select "Other"
        ProviderSelected --> ReadyToGenerate: Other Provider
        CustomURL --> ReadyToGenerate: Enter URL
    }
    
    state CodeDisplayed {
        [*] --> ViewingMain
        ViewingMain --> ViewingVariables: Switch Tab
        ViewingVariables --> ViewingProviders: Switch Tab
        ViewingProviders --> ViewingMain: Switch Tab
        ViewingMain --> Copying: Copy Code
        ViewingMain --> Downloading: Download Files
    }
```

### 6. Error Handling Flow

```mermaid
flowchart TD
    A[User Action] --> B{Validation}
    
    B -->|No File| C[Show: Upload file first]
    B -->|Invalid File Type| D[Show: Invalid file type]
    B -->|No Provider| E[Show: Select provider]
    B -->|Invalid Custom URL| F[Show: Invalid URL format]
    B -->|Valid| G[Process Request]
    
    G --> H{Backend Processing}
    
    H -->|Parse Error| I[Show: Parse failed]
    H -->|Generation Error| J[Show: Generation failed]
    H -->|Success| K[Display Results]
    
    C --> L[User Corrects]
    D --> L
    E --> L
    F --> L
    I --> L
    J --> L
    
    L --> A
    
    style C fill:#f8d7da
    style D fill:#f8d7da
    style E fill:#f8d7da
    style F fill:#f8d7da
    style I fill:#f8d7da
    style J fill:#f8d7da
    style K fill:#d4edda
```

## Provider Architecture

### Supported Providers

The application supports 10 cloud providers through a flexible architecture:

```mermaid
graph TB
    subgraph "Provider Selection"
        UI[User Interface]
        DD[Dropdown Menu]
    end
    
    subgraph "Predefined Providers"
        IBM[IBM Cloud]
        Azure[Microsoft Azure]
        GCP[Google Cloud]
        AWS[Amazon Web Services]
        K8s[Kubernetes]
        TFC[Terraform Cloud]
        Instana[Instana]
        Vault[HashiCorp Vault]
        Turbo[Turbonomic]
    end
    
    subgraph "Custom Provider"
        Other[Other]
        URL[GitHub URL Parser]
        Extract[Extract Provider Info]
    end
    
    subgraph "Configuration"
        Config[Provider Config]
        Vars[Variables]
        Provider[Provider Block]
    end
    
    UI --> DD
    DD --> IBM
    DD --> Azure
    DD --> GCP
    DD --> AWS
    DD --> K8s
    DD --> TFC
    DD --> Instana
    DD --> Vault
    DD --> Turbo
    DD --> Other
    
    IBM --> Config
    Azure --> Config
    GCP --> Config
    AWS --> Config
    K8s --> Config
    TFC --> Config
    Instana --> Config
    Vault --> Config
    Turbo --> Config
    
    Other --> URL
    URL --> Extract
    Extract --> Config
    
    Config --> Vars
    Config --> Provider
    
    style Other fill:#ff6b6b
    style URL fill:#ff6b6b
    style Extract fill:#ff6b6b
```

### Provider Configuration Structure

Each provider has a standardized configuration:

```python
PROVIDER_CONFIGS = {
    'provider_name': {
        'source': 'organization/provider',
        'version': '>= x.y.z',
        'docs': 'https://registry.terraform.io/...'
    }
}
```

### Custom Provider URL Parsing

```mermaid
flowchart LR
    A[GitHub URL] --> B[Regex Match]
    B --> C{Valid Format?}
    
    C -->|Yes| D[Extract Organization]
    C -->|No| E[Return Error]
    
    D --> F[Extract Provider Name]
    F --> G[Build Source Path]
    G --> H[Generate Docs URL]
    H --> I[Create Config Object]
    
    I --> J[Provider Config]
    
    style A fill:#e8f4fd
    style J fill:#d4edda
    style E fill:#f8d7da
```

**URL Format**: `https://github.com/{org}/terraform-provider-{name}`

**Example**:
- Input: `https://github.com/IBM/terraform-provider-turbonomic`
- Organization: `IBM`
- Provider Name: `turbonomic`
- Source: `IBM/turbonomic`
- Docs: `https://registry.terraform.io/providers/IBM/turbonomic/latest/docs`

### Provider-Specific Variables

Each provider generates appropriate authentication and configuration variables:

| Provider | Key Variables | Authentication |
|----------|--------------|----------------|
| IBM Cloud | `ibmcloud_api_key`, `region`, `resource_group_id` | API Key |
| Azure | `subscription_id`, `tenant_id`, `location` | Service Principal |
| Google Cloud | `project_id`, `region` | Service Account |
| AWS | `region` | Access Key/Secret |
| Kubernetes | `config_path`, `config_context` | Kubeconfig |
| Terraform Cloud | `tfe_token`, `organization` | API Token |
| Instana | API Key-based | API Key |
| Vault | Token-based | Vault Token |
| Turbonomic | API Key-based | API Key |
| Custom | `api_key`, `region` | Generic |

```

    K --> M[Create variables.tf]
    K --> N[Create providers.tf]
    
    L --> O[Return Files]
    M --> O
    N --> O
```

## Resource Mapping

### IBM Cloud Shape to Terraform Resource Mapping

| Draw.io Shape | Terraform Resource | Service Type |
|---------------|-------------------|--------------|
| `mxgraph.ibm_cloud.ibm-cloud--vpc` | `ibm_is_vpc` | VPC |
| `mxgraph.ibm_cloud.ibm-watsonx--orchestrate` | `ibm_resource_instance` | watsonx-orchestrate |
| `mxgraph.ibm_cloud.watsonx-governance` | `ibm_resource_instance` | watsonx-governance |
| `mxgraph.ibm_cloud.watsonx-ai` | `ibm_resource_instance` | watsonx-ai |
| `mxgraph.ibm_cloud.ibm-cloud` | `ibm_resource_group` | Resource Group |

## File Structure

```
terraform-builder/
│
├── backend/                      # Backend Python modules
│   ├── app.py                   # Flask API server
│   ├── drawio_parser.py         # XML parser for Draw.io
│   └── terraform_generator.py   # Terraform code generator
│
├── frontend/                     # Frontend web files
│   ├── index.html               # Main UI
│   ├── styles.css               # Styling
│   └── app.js                   # Client-side logic
│
├── k8s/                         # Kubernetes deployment files
│   ├── deployment.yaml          # Deployment and Service manifests
│   ├── configmap.yaml           # Application configuration
│   └── README.md                # Kubernetes deployment guide
│
├── Docs/                        # Documentation
│   └── Architecture.md          # This file
│
├── scripts/                     # Utility scripts
│   ├── start.sh                # Start application
│   ├── stop.sh                 # Stop application
│   └── validate_terraform.py   # Terraform validation
│
├── _diagrams/                   # Example diagrams
│   └── d1.drawio               # Sample IBM Cloud diagram
│
├── _images/                     # Project images
├── _sources/                    # Reference sources
│
├── Dockerfile                   # Docker image definition
├── requirements.txt             # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # Project documentation
```

## Technology Stack

### Frontend
- **HTML5**: Structure and layout
- **CSS3**: Styling and responsive design
- **JavaScript (ES6+)**: Client-side logic
- **Draw.io Viewer**: Embedded diagram rendering

### Backend
- **Python 3.8+**: Programming language
- **Flask 3.0.0**: Web framework
- **Flask-CORS 4.0.0**: Cross-origin resource sharing
- **lxml 5.1.0**: XML parsing library

### Data Formats
- **Draw.io XML**: Input diagram format
- **JSON**: API communication
- **HCL (HashiCorp Configuration Language)**: Terraform output

## Security Considerations

1. **Input Validation**:
   - File type validation on upload
   - XML parsing with error handling
   - Sanitization of resource names

2. **CORS Configuration**:
   - Configured for local development
   - Should be restricted in production

3. **File Handling**:
   - Temporary file storage with cleanup
   - No persistent storage of user data

4. **API Security**:
   - Health check endpoint for monitoring
   - Error handling without exposing internals

## Scalability Considerations

### Current Limitations
- Single-threaded Flask server
- In-memory processing
- No persistent storage
- No user authentication

### Future Enhancements
1. **Multi-user Support**:
   - User authentication and sessions
   - Project management
   - Diagram versioning

2. **Enhanced Processing**:
   - Asynchronous processing for large diagrams
   - Caching of parsed results
   - Batch processing support

3. **Extended Features**:
   - Support for more IBM Cloud resources
   - Terraform state management
   - Direct deployment integration
   - Diagram validation and suggestions

4. **Production Deployment**:
   - Container orchestration (Kubernetes)
   - WSGI server (Gunicorn/uWSGI)
   - Load balancing
   - Database integration
   - Cloud deployment (IBM Cloud, AWS, Azure, GCP)
   - CI/CD pipeline integration

## Error Handling

### Frontend
- File validation before upload
- API error response handling
- User-friendly error notifications
- Graceful degradation

### Backend
- Try-catch blocks for all operations
- Detailed error messages in development
- Generic error messages in production
- Logging for debugging

## Performance Optimization

1. **Frontend**:
   - Lazy loading of diagram viewer
   - Debounced resize operations
   - Efficient DOM manipulation

2. **Backend**:
   - Efficient XML parsing with lxml
   - Minimal memory footprint
   - Quick response times for typical diagrams

## Testing Strategy

### Unit Testing
- Parser component tests
- Generator component tests
- API endpoint tests

### Integration Testing
- End-to-end workflow tests
- File upload and processing
- Code generation validation

### Manual Testing
- UI/UX testing
- Cross-browser compatibility
- Responsive design validation

## Deployment

### Development
```bash
python backend/app.py
```

### Docker Deployment

#### Build Docker Image
```bash
docker build -t terraform-builder:latest .
```

#### Run Container
```bash
docker run -d \
  --name terraform-builder \
  -p 5002:5002 \
  -e PORT=5002 \
  -e DEBUG=False \
  terraform-builder:latest
```

#### Docker Features
- Multi-stage build for optimized image size
- Health checks for container monitoring
- Non-root user for security
- Minimal base image (python:3.11-slim)
- Automatic dependency installation

### Kubernetes Deployment

#### Architecture Overview

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "Namespace: default"
            CM[ConfigMap<br/>terraform-builder-config]
            
            subgraph "Deployment"
                POD1[Pod 1<br/>terraform-builder]
                POD2[Pod 2<br/>terraform-builder]
            end
            
            SVC[Service<br/>terraform-builder<br/>LoadBalancer]
        end
    end
    
    USER[Users] -->|HTTP/80| SVC
    SVC -->|Port 5002| POD1
    SVC -->|Port 5002| POD2
    CM -.->|Config| POD1
    CM -.->|Config| POD2
    
    style USER fill:#0f62fe,color:#fff
    style SVC fill:#24a148,color:#fff
    style POD1 fill:#8a3ffc,color:#fff
    style POD2 fill:#8a3ffc,color:#fff
    style CM fill:#fa4d56,color:#fff
```

#### Kubernetes Components

1. **ConfigMap** (`k8s/configmap.yaml`):
   - Application configuration
   - Environment variables
   - Settings for different environments

2. **Deployment** (`k8s/deployment.yaml`):
   - 2 replica pods for high availability
   - Resource limits and requests
   - Liveness and readiness probes
   - Rolling update strategy

3. **Service** (`k8s/deployment.yaml`):
   - LoadBalancer type for external access
   - Port mapping (80 → 5002)
   - Pod selector for routing

#### Quick Start

```bash
# Build and tag the image
docker build -t terraform-builder:latest .

# Apply Kubernetes manifests
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml

# Check deployment status
kubectl get pods -l app=terraform-builder
kubectl get service terraform-builder

# Access the application
kubectl port-forward service/terraform-builder 8080:80
```

#### Health Checks

The deployment includes:
- **Liveness Probe**: Checks if container is running (restarts if failing)
- **Readiness Probe**: Checks if container is ready to serve traffic
- Both use `/api/health` endpoint

#### Scaling

```bash
# Manual scaling
kubectl scale deployment terraform-builder --replicas=3

# Auto-scaling
kubectl autoscale deployment terraform-builder \
  --min=2 --max=5 --cpu-percent=80
```

#### Resource Management

Default resource allocation per pod:
- **Requests**: 256Mi memory, 250m CPU
- **Limits**: 512Mi memory, 500m CPU

Adjust based on workload requirements in `k8s/deployment.yaml`.

### Production Recommendations

1. **Container Security**:
   - Use non-root user
   - Scan images for vulnerabilities
   - Keep base images updated
   - Use private container registry

2. **Kubernetes Best Practices**:
   - Use namespaces for isolation
   - Implement network policies
   - Configure resource quotas
   - Enable pod security policies
   - Use secrets for sensitive data

3. **High Availability**:
   - Multiple replicas (minimum 2)
   - Pod anti-affinity rules
   - Health checks configured
   - Rolling updates enabled

4. **Monitoring and Logging**:
   - Prometheus metrics
   - Centralized logging (ELK, Loki)
   - Application performance monitoring
   - Alert configuration

5. **Networking**:
   - Use Ingress for HTTP routing
   - Configure TLS/SSL certificates
   - Implement rate limiting
   - Set up proper CORS settings

6. **Storage**:
   - Use PersistentVolumeClaims for output files
   - Configure backup strategies
   - Implement data retention policies

For detailed Kubernetes deployment instructions, see [k8s/README.md](../k8s/README.md).

## Monitoring and Logging

### Health Checks
- `/api/health` endpoint for service status
- Response time monitoring
- Error rate tracking

### Logging
- Request/response logging
- Error logging with stack traces
- Performance metrics

## Maintenance

### Regular Updates
- Python dependencies
- Security patches
- IBM Cloud resource definitions
- Draw.io shape library updates

### Code Quality
- Follow PEP 8 style guide
- Type hints for Python code
- JSDoc comments for JavaScript
- Regular code reviews

## Conclusion

The Terraform Builder architecture is designed to be simple, maintainable, and extensible. The clear separation of concerns between frontend and backend, combined with modular component design, allows for easy enhancement and scaling as requirements evolve.