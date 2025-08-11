#!/bin/bash

# AI Agent Browser System - Installation Script
# Script de instalación para Linux/macOS

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

# Function to install system dependencies
install_system_deps() {
    local os=$(detect_os)
    
    print_status "Instalando dependencias del sistema para $os..."
    
    if [[ "$os" == "linux" ]]; then
        # Detect Linux distribution
        if command_exists apt-get; then
            # Ubuntu/Debian
            sudo apt-get update
            sudo apt-get install -y python3 python3-pip python3-venv chromium-browser curl
        elif command_exists yum; then
            # CentOS/RHEL/Fedora
            sudo yum install -y python3 python3-pip chromium curl
        elif command_exists dnf; then
            # Fedora
            sudo dnf install -y python3 python3-pip chromium curl
        elif command_exists pacman; then
            # Arch Linux
            sudo pacman -S --noconfirm python python-pip chromium curl
        else
            print_warning "Distribución Linux no soportada. Instala manualmente: python3, python3-pip, chromium"
        fi
    elif [[ "$os" == "macos" ]]; then
        # macOS
        if command_exists brew; then
            brew install python3 chromium curl
        else
            print_warning "Homebrew no encontrado. Instala manualmente: python3, chromium"
        fi
    fi
}

# Function to create virtual environment
create_venv() {
    print_status "Creando entorno virtual..."
    
    if [[ -d "venv" ]]; then
        print_warning "El entorno virtual ya existe. Eliminando..."
        rm -rf venv
    fi
    
    python3 -m venv venv
    print_success "Entorno virtual creado"
}

# Function to activate virtual environment and install Python dependencies
install_python_deps() {
    print_status "Activando entorno virtual e instalando dependencias Python..."
    
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install Python dependencies
    if [[ -f "requirements.txt" ]]; then
        pip install -r requirements.txt
        print_success "Dependencias Python instaladas"
    else
        print_error "requirements.txt no encontrado"
        exit 1
    fi
}

# Function to install Playwright browsers
install_playwright() {
    print_status "Instalando navegadores Playwright..."
    
    source venv/bin/activate
    
    if command_exists playwright; then
        playwright install chromium
        print_success "Navegadores Playwright instalados"
    else
        print_warning "Playwright no encontrado. Instalando..."
        pip install playwright
        playwright install chromium
        print_success "Playwright y navegadores instalados"
    fi
}

# Function to setup environment file
setup_env() {
    print_status "Configurando archivo de variables de entorno..."
    
    if [[ ! -f ".env" ]]; then
        if [[ -f ".env.example" ]]; then
            cp .env.example .env
            print_success "Archivo .env creado desde .env.example"
            print_warning "IMPORTANTE: Edita .env con tus API keys antes de usar el sistema"
        else
            print_warning ".env.example no encontrado. Creando .env básico..."
            cat > .env << EOF
# AI Agent Browser System Configuration
BROWSER_HEADLESS=false
BROWSER_TIMEOUT=30000
HOST=0.0.0.0
PORT=8000
DEBUG=false
LOG_LEVEL=INFO
LOG_FILE=ai_agent.log

# Add your API keys here:
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
# GOOGLE_API_KEY=your_key_here
# DEEPSEEK_API_KEY=your_key_here
EOF
            print_success "Archivo .env básico creado"
        fi
    else
        print_warning "Archivo .env ya existe"
    fi
}

# Function to create logs directory
create_logs_dir() {
    print_status "Creando directorio de logs..."
    
    mkdir -p logs
    print_success "Directorio de logs creado"
}

# Function to set permissions
set_permissions() {
    print_status "Configurando permisos..."
    
    chmod +x start.py
    chmod +x cli_client.py
    chmod +x install.sh
    
    print_success "Permisos configurados"
}

# Function to run system check
run_system_check() {
    print_status "Verificando instalación..."
    
    source venv/bin/activate
    
    if python3 -c "import fastapi, selenium, playwright" 2>/dev/null; then
        print_success "Todas las dependencias Python están instaladas"
    else
        print_error "Algunas dependencias Python no están instaladas correctamente"
        exit 1
    fi
    
    if command_exists chromium || command_exists chromium-browser; then
        print_success "Navegador Chromium encontrado"
    else
        print_warning "Navegador Chromium no encontrado. El sistema puede no funcionar correctamente"
    fi
}

# Function to show next steps
show_next_steps() {
    echo
    echo -e "${GREEN}🎉 INSTALACIÓN COMPLETADA EXITOSAMENTE!${NC}"
    echo
    echo "📋 PRÓXIMOS PASOS:"
    echo "1. Edita el archivo .env con tus API keys (opcional pero recomendado)"
    echo "2. Ejecuta el sistema: ./start.py"
    echo "3. O ejecuta directamente: python3 start.py"
    echo
    echo "🌐 INTERFAZ WEB: http://localhost:8000"
    echo "💻 CLI: python3 cli_client.py"
    echo "📚 API DOCS: http://localhost:8000/docs"
    echo
    echo "🔑 OBTENER API KEYS:"
    echo "• OpenAI: https://platform.openai.com/api-keys"
    echo "• Anthropic: https://console.anthropic.com/"
    echo "• Google: https://makersuite.google.com/app/apikey"
    echo "• DeepSeek: https://platform.deepseek.com/"
    echo
    echo "📖 DOCUMENTACIÓN: README.md"
    echo
}

# Main installation function
main() {
    echo -e "${BLUE}🤖 AI AGENT BROWSER SYSTEM - INSTALADOR${NC}"
    echo "=================================================="
    echo
    
    # Check if running as root
    if [[ $EUID -eq 0 ]]; then
        print_error "No ejecutes este script como root"
        exit 1
    fi
    
    # Check Python version
    if ! command_exists python3; then
        print_error "Python 3 no está instalado"
        exit 1
    fi
    
    python_version=$(python3 --version | cut -d' ' -f2)
    print_status "Python version: $python_version"
    
    # Check if we're in the right directory
    if [[ ! -f "start.py" ]]; then
        print_error "Ejecuta este script desde el directorio raíz del proyecto"
        exit 1
    fi
    
    # Installation steps
    install_system_deps
    create_venv
    install_python_deps
    install_playwright
    setup_env
    create_logs_dir
    set_permissions
    run_system_check
    show_next_steps
}

# Run main function
main "$@"