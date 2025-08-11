#!/usr/bin/env python3
"""
AI Agent Browser System - Startup Script
Script principal para iniciar el sistema
"""

import asyncio
import sys
import os
from typing import Optional

def print_banner():
    """Print the system banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🤖 AI AGENT BROWSER SYSTEM                ║
    ║                                                              ║
    ║    Sistema inteligente para interactuar con múltiples       ║
    ║    servicios de IA a través de APIs y web scraping          ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_menu():
    """Print the main menu"""
    menu = """
    🚀 SELECCIONA EL MODO DE INICIO:
    
    1. 🌐 Interfaz Web (Recomendado)
       - Dashboard moderno y responsive
       - Acceso desde cualquier navegador
       - Interfaz gráfica intuitiva
    
    2. 💻 Interfaz de Línea de Comandos
       - Modo interactivo en terminal
       - Comandos rápidos y eficientes
       - Ideal para automatización
    
    3. 🔧 Solo API REST
       - Solo servidor backend
       - Para integración con otros sistemas
       - Sin interfaz de usuario
    
    4. 📊 Ver Estado del Sistema
       - Verificar configuración
       - Estado de servicios
       - Diagnóstico del sistema
    
    5. ❓ Ayuda y Configuración
       - Documentación
       - Configuración de variables de entorno
       - Solución de problemas
    
    0. 🚪 Salir
    
    """
    print(menu)

async def start_web_interface():
    """Start the web interface"""
    print("\n🌐 Iniciando interfaz web...")
    print("📱 El sistema estará disponible en: http://localhost:8000")
    print("⏹️  Presiona Ctrl+C para detener")
    
    try:
        from api_server import app
        import uvicorn
        from config import Config
        
        uvicorn.run(
            app,
            host=Config.HOST,
            port=Config.PORT,
            log_level=Config.LOG_LEVEL.lower()
        )
    except KeyboardInterrupt:
        print("\n✅ Servidor web detenido")
    except Exception as e:
        print(f"❌ Error al iniciar interfaz web: {e}")

async def start_cli_interface():
    """Start the CLI interface"""
    print("\n💻 Iniciando interfaz de línea de comandos...")
    
    try:
        from cli_client import CLIClient
        
        cli = CLIClient()
        await cli.init()
        await cli.interactive_mode()
        await cli.close()
        
    except Exception as e:
        print(f"❌ Error al iniciar CLI: {e}")

async def start_api_only():
    """Start only the API server"""
    print("\n🔧 Iniciando solo servidor API...")
    print("📡 API disponible en: http://localhost:8000/api")
    print("📚 Documentación: http://localhost:8000/docs")
    print("⏹️  Presiona Ctrl+C para detener")
    
    try:
        from api_server import app
        import uvicorn
        from config import Config
        
        # Remove HTML routes for API-only mode
        app.routes = [route for route in app.routes if route.path.startswith('/api')]
        
        uvicorn.run(
            app,
            host=Config.HOST,
            port=Config.PORT,
            log_level=Config.LOG_LEVEL.lower()
        )
    except KeyboardInterrupt:
        print("\n✅ Servidor API detenido")
    except Exception as e:
        print(f"❌ Error al iniciar API: {e}")

async def check_system_status():
    """Check system status and configuration"""
    print("\n📊 VERIFICANDO ESTADO DEL SISTEMA...")
    print("=" * 50)
    
    try:
        from config import Config
        
        # Check configuration
        print("🔧 CONFIGURACIÓN:")
        print(f"   Host: {Config.HOST}")
        print(f"   Puerto: {Config.PORT}")
        print(f"   Modo Debug: {Config.DEBUG}")
        print(f"   Navegador Headless: {Config.BROWSER_HEADLESS}")
        print(f"   Timeout: {Config.BROWSER_TIMEOUT}ms")
        
        print("\n🤖 SERVICIOS DE IA:")
        for service_name, config in Config.AI_SERVICES.items():
            enabled = config.get("enabled", False)
            api_key = Config.get_api_key(service_name)
            
            status = "✅" if enabled else "❌"
            api_status = "🔑" if api_key else "🌐"
            
            print(f"   {status} {service_name.upper()}: {'Habilitado' if enabled else 'Deshabilitado'}")
            print(f"      {api_status} API: {'Disponible' if api_key else 'Solo Web'}")
        
        print("\n📁 ARCHIVOS DEL SISTEMA:")
        required_files = [
            'config.py',
            'browser_manager.py',
            'ai_service_manager.py',
            'api_server.py',
            'cli_client.py'
        ]
        
        for file in required_files:
            if os.path.exists(file):
                print(f"   ✅ {file}")
            else:
                print(f"   ❌ {file} (FALTANTE)")
        
        print("\n🔑 VARIABLES DE ENTORNO:")
        env_vars = [
            'OPENAI_API_KEY',
            'ANTHROPIC_API_KEY',
            'GOOGLE_API_KEY',
            'DEEPSEEK_API_KEY'
        ]
        
        for var in env_vars:
            value = os.getenv(var)
            if value:
                print(f"   ✅ {var}: {'*' * min(len(value), 8)}...")
            else:
                print(f"   ❌ {var}: No configurada")
        
        print("\n" + "=" * 50)
        print("✅ Verificación completada")
        
    except Exception as e:
        print(f"❌ Error al verificar estado: {e}")

def show_help_and_config():
    """Show help and configuration information"""
    help_text = """
    📚 AYUDA Y CONFIGURACIÓN
    
    🚀 INICIO RÁPIDO:
    1. Copia .env.example a .env
    2. Configura tus API keys en .env
    3. Instala dependencias: pip install -r requirements.txt
    4. Ejecuta este script: python start.py
    
    🔑 CONFIGURAR API KEYS:
    - OpenAI: https://platform.openai.com/api-keys
    - Anthropic: https://console.anthropic.com/
    - Google: https://makersuite.google.com/app/apikey
    - DeepSeek: https://platform.deepseek.com/
    
    📁 ARCHIVOS IMPORTANTES:
    - .env: Variables de entorno (crear desde .env.example)
    - requirements.txt: Dependencias Python
    - README.md: Documentación completa
    
    🐛 PROBLEMAS COMUNES:
    - "Chrome not found": Instalar Chrome/Chromium
    - "API key invalid": Verificar variables de entorno
    - "Element not found": Los selectores web pueden cambiar
    
    📖 DOCUMENTACIÓN:
    - README.md: Guía completa del sistema
    - Comandos CLI: python cli_client.py --help
    - API Docs: http://localhost:8000/docs (cuando esté ejecutándose)
    
    💡 CONSEJOS:
    - Usa API keys para mejor rendimiento
    - El sistema automáticamente usa web scraping como respaldo
    - Mantén actualizado el sistema
    """
    print(help_text)

async def main():
    """Main function"""
    print_banner()
    
    while True:
        print_menu()
        
        try:
            choice = input("\n🎯 Selecciona una opción (0-5): ").strip()
            
            if choice == "0":
                print("\n👋 ¡Hasta luego! Gracias por usar AI Agent Browser System")
                break
            elif choice == "1":
                await start_web_interface()
            elif choice == "2":
                await start_cli_interface()
            elif choice == "3":
                await start_api_only()
            elif choice == "4":
                await check_system_status()
            elif choice == "5":
                show_help_and_config()
            else:
                print("❌ Opción inválida. Por favor selecciona 0-5")
            
            if choice in ["1", "2", "3"]:
                # After starting a service, ask if user wants to continue
                continue_choice = input("\n🔄 ¿Quieres volver al menú principal? (s/n): ").strip().lower()
                if continue_choice not in ['s', 'si', 'sí', 'y', 'yes']:
                    print("\n👋 ¡Hasta luego!")
                    break
                    
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except EOFError:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            print("💡 Intenta verificar la configuración del sistema")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!")
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        sys.exit(1)