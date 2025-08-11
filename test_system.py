#!/usr/bin/env python3
"""
Test script for AI Agent Browser System
Script de prueba para el Sistema de Agente Browser de IA
"""

import sys
import os
import asyncio
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Probando importaciones...")
    
    try:
        import config
        print("✅ config.py - OK")
    except ImportError as e:
        print(f"❌ config.py - Error: {e}")
        return False
    
    try:
        import browser_manager
        print("✅ browser_manager.py - OK")
    except ImportError as e:
        print(f"❌ browser_manager.py - Error: {e}")
        return False
    
    try:
        import ai_service_manager
        print("✅ ai_service_manager.py - OK")
    except ImportError as e:
        print(f"❌ ai_service_manager.py - Error: {e}")
        return False
    
    try:
        import api_server
        print("✅ api_server.py - OK")
    except ImportError as e:
        print(f"❌ api_server.py - Error: {e}")
        return False
    
    try:
        import cli_client
        print("✅ cli_client.py - OK")
    except ImportError as e:
        print(f"❌ cli_client.py - Error: {e}")
        return False
    
    return True

def test_config():
    """Test configuration loading"""
    print("\n🔧 Probando configuración...")
    
    try:
        from config import Config
        
        # Test basic config
        print(f"✅ Puerto del servidor: {Config.PORT}")
        print(f"✅ Host del servidor: {Config.HOST}")
        print(f"✅ Nivel de log: {Config.LOG_LEVEL}")
        
        # Test AI service config
        services = ['chatgpt', 'claude', 'gemini', 'deepseek']
        for service in services:
            config = Config.get_ai_service_config(service)
            enabled = Config.is_service_enabled(service)
            print(f"✅ {service.title()}: {'Habilitado' if enabled else 'Deshabilitado'}")
        
        return True
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False

def test_file_structure():
    """Test if all required files exist"""
    print("\n📁 Probando estructura de archivos...")
    
    required_files = [
        'start.py',
        'config.py',
        'browser_manager.py',
        'ai_service_manager.py',
        'api_server.py',
        'cli_client.py',
        'requirements.txt',
        '.env.example',
        'README.md',
        'install.sh'
    ]
    
    required_dirs = ['logs']
    
    all_good = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} - Existe")
        else:
            print(f"❌ {file} - No existe")
            all_good = False
    
    for dir_name in required_dirs:
        if os.path.isdir(dir_name):
            print(f"✅ {dir_name}/ - Existe")
        else:
            print(f"❌ {dir_name}/ - No existe")
            all_good = False
    
    return all_good

def test_environment():
    """Test environment setup"""
    print("\n🌍 Probando entorno...")
    
    try:
        # Check Python version
        python_version = sys.version_info
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        if python_version < (3, 8):
            print("❌ Se requiere Python 3.8 o superior")
            return False
        
        # Check if we're in a virtual environment
        if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            print("✅ Entorno virtual activado")
        else:
            print("⚠️  No estás en un entorno virtual (recomendado)")
        
        # Check current working directory
        cwd = os.getcwd()
        print(f"✅ Directorio de trabajo: {cwd}")
        
        return True
    except Exception as e:
        print(f"❌ Error verificando entorno: {e}")
        return False

async def test_async_components():
    """Test async components"""
    print("\n⚡ Probando componentes asíncronos...")
    
    try:
        # Test if we can create basic async objects
        from browser_manager import BrowserManager
        from ai_service_manager import AIServiceManager
        
        print("✅ Módulos asíncronos importados correctamente")
        
        # Test config loading
        from config import Config
        print("✅ Configuración cargada correctamente")
        
        return True
    except Exception as e:
        print(f"❌ Error en componentes asíncronos: {e}")
        return False

def main():
    """Main test function"""
    print("🤖 AI AGENT BROWSER SYSTEM - PRUEBA DEL SISTEMA")
    print("=" * 50)
    
    tests = [
        ("Importaciones", test_imports),
        ("Estructura de archivos", test_file_structure),
        ("Entorno", test_environment),
        ("Configuración", test_config),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Ejecutando: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Error ejecutando {test_name}: {e}")
            results.append((test_name, False))
    
    # Test async components
    print(f"\n🧪 Ejecutando: Componentes asíncronos")
    try:
        result = asyncio.run(test_async_components())
        results.append(("Componentes asíncronos", result))
    except Exception as e:
        print(f"❌ Error ejecutando componentes asíncronos: {e}")
        results.append(("Componentes asíncronos", False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE PRUEBAS:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡SISTEMA LISTO PARA USAR!")
        print("\n📋 PRÓXIMOS PASOS:")
        print("1. Ejecuta: ./install.sh (para instalar dependencias)")
        print("2. Ejecuta: python3 start.py (para iniciar el sistema)")
        print("3. O ejecuta: ./start.py")
    else:
        print("⚠️  Algunas pruebas fallaron. Revisa los errores arriba.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())