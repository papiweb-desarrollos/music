#!/usr/bin/env python3
"""
Command Line Interface for AI Agent Browser System
"""

import asyncio
import argparse
import json
import sys
from typing import Dict, Any, List
from ai_service_manager import AIServiceManager
from config import Config

class CLIClient:
    """Command Line Interface for the AI Agent Browser System"""
    
    def __init__(self):
        self.ai_manager = AIServiceManager()
        self.running = True
    
    async def init(self):
        """Initialize the CLI client"""
        try:
            print("🚀 Inicializando AI Agent Browser System...")
            await self.ai_manager.init_browsers()
            print("✅ Sistema inicializado correctamente")
        except Exception as e:
            print(f"❌ Error al inicializar: {e}")
            sys.exit(1)
    
    async def interactive_mode(self):
        """Run interactive mode"""
        print("\n" + "="*60)
        print("🤖 AI AGENT BROWSER SYSTEM - MODO INTERACTIVO")
        print("="*60)
        print("Comandos disponibles:")
        print("  /help     - Mostrar ayuda")
        print("  /status   - Mostrar estado de servicios")
        print("  /clear    - Limpiar historial")
        print("  /quit     - Salir")
        print("  /all      - Enviar mensaje a todos los servicios")
        print("="*60)
        
        while self.running:
            try:
                user_input = input("\n💬 Tu mensaje (o comando): ").strip()
                
                if not user_input:
                    continue
                
                if user_input.startswith('/'):
                    await self.handle_command(user_input)
                else:
                    await self.handle_message(user_input)
                    
            except KeyboardInterrupt:
                print("\n\n👋 ¡Hasta luego!")
                break
            except EOFError:
                break
    
    async def handle_command(self, command: str):
        """Handle CLI commands"""
        cmd = command.lower()
        
        if cmd == '/help':
            self.show_help()
        elif cmd == '/status':
            await self.show_status()
        elif cmd == '/clear':
            await self.clear_history()
        elif cmd == '/quit':
            self.running = False
            print("👋 Cerrando sistema...")
        elif cmd == '/all':
            await self.prompt_for_all_services()
        else:
            print(f"❌ Comando desconocido: {command}")
            print("💡 Usa /help para ver comandos disponibles")
    
    async def handle_message(self, message: str):
        """Handle user message"""
        print("\n🔍 Selecciona el servicio de IA:")
        print("1. ChatGPT")
        print("2. Claude")
        print("3. Gemini")
        print("4. DeepSeek")
        print("5. Todos los servicios")
        
        try:
            choice = input("Selecciona (1-5): ").strip()
            
            if choice == "1":
                await self.send_to_service("chatgpt", message)
            elif choice == "2":
                await self.send_to_service("claude", message)
            elif choice == "3":
                await self.send_to_service("gemini", message)
            elif choice == "4":
                await self.send_to_service("deepseek", message)
            elif choice == "5":
                await self.send_to_all_services(message)
            else:
                print("❌ Opción inválida")
                
        except KeyboardInterrupt:
            print("\n⏹️ Operación cancelada")
    
    async def send_to_service(self, service_name: str, message: str):
        """Send message to a specific service"""
        try:
            print(f"\n📤 Enviando mensaje a {service_name.upper()}...")
            
            response = await self.ai_manager.send_message(
                service_name=service_name,
                message=message
            )
            
            if "error" in response:
                print(f"❌ Error: {response['error']}")
            else:
                print(f"\n🤖 {service_name.upper()} responde:")
                print(f"📝 {response['response']}")
                print(f"🔧 Método: {response.get('method', 'N/A')}")
                print(f"⏰ {response['timestamp']}")
                
        except Exception as e:
            print(f"❌ Error al enviar mensaje: {e}")
    
    async def send_to_all_services(self, message: str):
        """Send message to all services"""
        try:
            print("\n📡 Enviando mensaje a todos los servicios...")
            
            responses = await self.ai_manager.send_message_all_services(message)
            
            print(f"\n📊 Respuestas de {len(responses)} servicios:")
            print("-" * 50)
            
            for response in responses:
                if isinstance(response, Exception):
                    print(f"❌ Error: {response}")
                elif "error" in response:
                    print(f"❌ {response['service']}: {response['error']}")
                else:
                    print(f"🤖 {response['service'].upper()}:")
                    print(f"   {response['response'][:100]}...")
                    print(f"   Método: {response.get('method', 'N/A')}")
                    print()
                    
        except Exception as e:
            print(f"❌ Error al enviar a todos los servicios: {e}")
    
    async def prompt_for_all_services(self):
        """Prompt user for message to send to all services"""
        try:
            message = input("💬 Mensaje para todos los servicios: ").strip()
            if message:
                await self.send_to_all_services(message)
        except KeyboardInterrupt:
            print("\n⏹️ Operación cancelada")
    
    async def show_status(self):
        """Show status of all services"""
        print("\n📊 ESTADO DE SERVICIOS:")
        print("-" * 40)
        
        for service_name, config in Config.AI_SERVICES.items():
            enabled = config.get("enabled", False)
            api_key = Config.get_api_key(service_name)
            
            status = "✅" if enabled else "❌"
            api_status = "🔑" if api_key else "🌐"
            
            print(f"{status} {service_name.upper()}: {'Habilitado' if enabled else 'Deshabilitado'}")
            print(f"   {api_status} API: {'Disponible' if api_key else 'Solo Web'}")
            print()
    
    async def clear_history(self):
        """Clear conversation history"""
        try:
            choice = input("¿Limpiar historial de todos los servicios? (s/n): ").strip().lower()
            if choice in ['s', 'si', 'sí', 'y', 'yes']:
                self.ai_manager.clear_conversation_history()
                print("🧹 Historial limpiado")
            else:
                print("⏹️ Operación cancelada")
        except KeyboardInterrupt:
            print("\n⏹️ Operación cancelada")
    
    def show_help(self):
        """Show help information"""
        help_text = """
📚 AYUDA - AI AGENT BROWSER SYSTEM

COMANDOS:
  /help     - Mostrar esta ayuda
  /status   - Mostrar estado de todos los servicios
  /clear    - Limpiar historial de conversaciones
  /quit     - Salir del sistema
  /all      - Enviar mensaje a todos los servicios

SERVICIOS DISPONIBLES:
  • ChatGPT (OpenAI)
  • Claude (Anthropic)
  • Gemini (Google)
  • DeepSeek

MÉTODOS DE CONEXIÓN:
  • API (si hay clave disponible)
  • Web Scraping (automático como respaldo)

CONFIGURACIÓN:
  • Las claves API se configuran en variables de entorno
  • El sistema automáticamente usa API cuando está disponible
  • Si no hay API, usa web scraping automáticamente

EJEMPLOS:
  • Escribe un mensaje normal para chatear
  • Usa /all para enviar a todos los servicios
  • Usa /status para ver el estado del sistema
        """
        print(help_text)
    
    async def close(self):
        """Close the CLI client"""
        try:
            await self.ai_manager.close()
            print("✅ Sistema cerrado correctamente")
        except Exception as e:
            print(f"❌ Error al cerrar: {e}")

async def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="AI Agent Browser System - CLI Client",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python cli_client.py                    # Modo interactivo
  python cli_client.py --help             # Mostrar ayuda
        """
    )
    
    parser.add_argument(
        '--message', '-m',
        help='Mensaje para enviar (modo no interactivo)'
    )
    
    parser.add_argument(
        '--service', '-s',
        choices=['chatgpt', 'claude', 'gemini', 'deepseek', 'all'],
        help='Servicio específico para enviar mensaje'
    )
    
    parser.add_argument(
        '--output', '-o',
        choices=['text', 'json'],
        default='text',
        help='Formato de salida (default: text)'
    )
    
    args = parser.parse_args()
    
    # Initialize CLI client
    cli = CLIClient()
    
    try:
        await cli.init()
        
        if args.message and args.service:
            # Non-interactive mode
            if args.service == 'all':
                await cli.send_to_all_services(args.message)
            else:
                await cli.send_to_service(args.service, args.message)
        else:
            # Interactive mode
            await cli.interactive_mode()
            
    except Exception as e:
        print(f"❌ Error fatal: {e}")
        sys.exit(1)
    finally:
        await cli.close()

if __name__ == "__main__":
    asyncio.run(main())