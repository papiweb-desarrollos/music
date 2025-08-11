#!/usr/bin/env python3
"""
AI Agent Browser System - Demo Script
Script de demostración del Sistema de Agente Browser de IA
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

async def main():
    """Main demo function"""
    print("🤖 AI AGENT BROWSER SYSTEM - DEMO")
    print("=" * 50)
    
    try:
        # Import the system components
        from config import Config
        from ai_service_manager import AIServiceManager
        
        print("✅ Sistema importado correctamente")
        
        # Show configuration
        print("\n🔧 CONFIGURACIÓN DEL SISTEMA:")
        print(f"   Puerto del servidor: {Config.PORT}")
        print(f"   Host del servidor: {Config.HOST}")
        print(f"   Nivel de log: {Config.LOG_LEVEL}")
        
        # Show AI services status
        print("\n🤖 SERVICIOS DE IA:")
        services = ["chatgpt", "claude", "gemini", "deepseek"]
        for service in services:
            status = "✅ Habilitado" if Config.is_service_enabled(service) else "❌ Deshabilitado"
            api_key = "🔑 Configurado" if Config.get_api_key(service) else "⚠️ Sin API key"
            print(f"   {service.upper()}: {status} - {api_key}")
        
        # Initialize AI Service Manager
        print("\n🚀 Inicializando gestor de servicios...")
        ai_manager = AIServiceManager()
        
        # Test browser initialization
        print("🌐 Inicializando navegadores...")
        await ai_manager.init_browsers()
        
        print("\n✅ DEMO COMPLETADO EXITOSAMENTE!")
        print("\n📋 PRÓXIMOS PASOS:")
        print("1. Configura tus API keys en el archivo .env")
        print("2. Ejecuta: python3 start.py")
        print("3. O ejecuta: ./start.py")
        print("4. Accede a la interfaz web en: http://localhost:8000")
        print("5. O usa la interfaz CLI desde el menú principal")
        
        # Clean up
        await ai_manager.close()
        
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("💡 Asegúrate de que todas las dependencias estén instaladas")
        print("   Ejecuta: ./install.sh")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        print("💡 Revisa los logs para más detalles")

if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())