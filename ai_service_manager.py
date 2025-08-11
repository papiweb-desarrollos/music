import asyncio
import json
import logging
import re
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import openai
import anthropic
import google.generativeai as genai
# Optional import for DeepSeek
try:
    from deepseek import DeepSeek
    DEEPSEEK_AVAILABLE = True
except ImportError:
    DEEPSEEK_AVAILABLE = False
    DeepSeek = None
from config import Config
from browser_manager import BrowserManager

class AIServiceManager:
    """Manages interactions with multiple AI services through API and web scraping"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.browser_manager = BrowserManager()
        self.conversation_history: Dict[str, List[Dict[str, Any]]] = {}
        
        # Initialize API clients
        self._init_api_clients()
        
    def _init_api_clients(self):
        """Initialize API clients for different AI services"""
        try:
            # OpenAI/ChatGPT
            if Config.get_api_key("openai"):
                openai.api_key = Config.get_api_key("openai")
                self.openai_client = openai.OpenAI()
                self.logger.info("OpenAI client initialized")
            
            # Anthropic/Claude
            if Config.get_api_key("anthropic"):
                self.anthropic_client = anthropic.Anthropic(
                    api_key=Config.get_api_key("anthropic")
                )
                self.logger.info("Anthropic client initialized")
            
            # Google/Gemini
            if Config.get_api_key("google"):
                genai.configure(api_key=Config.get_api_key("google"))
                self.gemini_model = genai.GenerativeModel('gemini-pro')
                self.logger.info("Google Gemini client initialized")
            
            # DeepSeek (optional)
            if Config.get_api_key("deepseek") and DEEPSEEK_AVAILABLE:
                self.deepseek_client = DeepSeek(
                    api_key=Config.get_api_key("deepseek")
                )
                self.logger.info("DeepSeek client initialized")
            elif Config.get_api_key("deepseek") and not DEEPSEEK_AVAILABLE:
                self.logger.warning("DeepSeek API key provided but package not available")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize API clients: {e}")
    
    async def init_browsers(self):
        """Initialize browser instances for web scraping"""
        try:
            await self.browser_manager.init_playwright()
            self.browser_manager.init_selenium()
            self.logger.info("Browser instances initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize browsers: {e}")
    
    async def send_message_api(self, service_name: str, message: str, 
                              system_prompt: str = None) -> Dict[str, Any]:
        """Send message using API if available"""
        try:
            if service_name == "chatgpt" and hasattr(self, 'openai_client'):
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt or "You are a helpful AI assistant."},
                        {"role": "user", "content": message}
                    ]
                )
                return {
                    "service": service_name,
                    "response": response.choices[0].message.content,
                    "method": "api",
                    "timestamp": datetime.now().isoformat()
                }
            
            elif service_name == "claude" and hasattr(self, 'anthropic_client'):
                response = self.anthropic_client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1000,
                    messages=[
                        {"role": "user", "content": message}
                    ]
                )
                return {
                    "service": service_name,
                    "response": response.content[0].text,
                    "method": "api",
                    "timestamp": datetime.now().isoformat()
                }
            
            elif service_name == "gemini" and hasattr(self, 'gemini_model'):
                response = self.gemini_model.generate_content(message)
                return {
                    "service": service_name,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
            
            elif service_name == "deepseek" and hasattr(self, 'deepseek_client'):
                response = self.deepseek_client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "user", "content": message}
                    ]
                )
                return {
                    "service": service_name,
                    "response": response.choices[0].message.content,
                    "method": "api",
                    "timestamp": datetime.now().isoformat()
                }
            
            else:
                return {
                    "service": service_name,
                    "error": "API not available, falling back to web scraping",
                    "method": "api",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"API error for {service_name}: {e}")
            return {
                "service": service_name,
                "error": str(e),
                "method": "api",
                "timestamp": datetime.now().isoformat()
            }
    
    async def send_message_web(self, service_name: str, message: str) -> Dict[str, Any]:
        """Send message using web scraping"""
        try:
            # Navigate to the service
            if not await self.browser_manager.navigate_to_service(service_name):
                return {
                    "service": service_name,
                    "error": "Failed to navigate to service",
                    "method": "web",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Service-specific selectors and interaction logic
            if service_name == "chatgpt":
                return await self._interact_chatgpt_web(message)
            elif service_name == "claude":
                return await self._interact_claude_web(message)
            elif service_name == "gemini":
                return await self._interact_gemini_web(message)
            elif service_name == "deepseek":
                return await self._interact_deepseek_web(message)
            else:
                return {
                    "service": service_name,
                    "error": "Unknown service",
                    "method": "web",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Web scraping error for {service_name}: {e}")
            return {
                "service": service_name,
                "error": str(e),
                "method": "web",
                "timestamp": datetime.now().isoformat()
            }
    
    async def _interact_chatgpt_web(self, message: str) -> Dict[str, Any]:
        """Interact with ChatGPT web interface"""
        try:
            # Wait for the input field
            input_selector = "textarea[data-id='root']"
            if not await self.browser_manager.wait_for_element("chatgpt", input_selector):
                return {"error": "Input field not found"}
            
            # Type the message
            await self.browser_manager.type_text("chatgpt", input_selector, message)
            
            # Click send button
            send_selector = "button[data-testid='send-button']"
            await self.browser_manager.click_element("chatgpt", send_selector)
            
            # Wait for response
            await asyncio.sleep(5)
            
            # Get response content
            response_selector = ".markdown"
            await self.browser_manager.wait_for_element("chatgpt", response_selector, 30000)
            
            content = await self.browser_manager.get_page_content("chatgpt")
            
            # Extract response using regex
            response_match = re.search(r'<div class="markdown">(.*?)</div>', content, re.DOTALL)
            response_text = response_match.group(1) if response_match else "Response not found"
            
            return {
                "service": "chatgpt",
                "response": response_text,
                "method": "web",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"ChatGPT web interaction failed: {e}"}
    
    async def _interact_claude_web(self, message: str) -> Dict[str, Any]:
        """Interact with Claude web interface"""
        try:
            # Wait for the input field
            input_selector = "div[contenteditable='true']"
            if not await self.browser_manager.wait_for_element("claude", input_selector):
                return {"error": "Input field not found"}
            
            # Type the message
            await self.browser_manager.type_text("claude", input_selector, message)
            
            # Press Enter to send
            await self.browser_manager.click_element("claude", input_selector)
            
            # Wait for response
            await asyncio.sleep(5)
            
            # Get response content
            response_selector = ".claude-response"
            await self.browser_manager.wait_for_element("claude", response_selector, 30000)
            
            content = await self.browser_manager.get_page_content("claude")
            
            # Extract response
            response_match = re.search(r'<div class="claude-response">(.*?)</div>', content, re.DOTALL)
            response_text = response_match.group(1) if response_match else "Response not found"
            
            return {
                "service": "claude",
                "response": response_text,
                "method": "web",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"Claude web interaction failed: {e}"}
    
    async def _interact_gemini_web(self, message: str) -> Dict[str, Any]:
        """Interact with Gemini web interface"""
        try:
            # Wait for the input field
            input_selector = "textarea[aria-label='Input field']"
            if not await self.browser_manager.wait_for_element("gemini", input_selector):
                return {"error": "Input field not found"}
            
            # Type the message
            await self.browser_manager.type_text("gemini", input_selector, message)
            
            # Click send button
            send_selector = "button[aria-label='Send message']"
            await self.browser_manager.click_element("gemini", send_selector)
            
            # Wait for response
            await asyncio.sleep(5)
            
            # Get response content
            response_selector = ".response-content"
            await self.browser_manager.wait_for_element("gemini", response_selector, 30000)
            
            content = await self.browser_manager.get_page_content("gemini")
            
            # Extract response
            response_match = re.search(r'<div class="response-content">(.*?)</div>', content, re.DOTALL)
            response_text = response_match.group(1) if response_match else "Response not found"
            
            return {
                "service": "gemini",
                "response": response_text,
                "method": "web",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"Gemini web interaction failed: {e}"}
    
    async def _interact_deepseek_web(self, message: str) -> Dict[str, Any]:
        """Interact with DeepSeek web interface"""
        try:
            # Wait for the input field
            input_selector = "textarea[placeholder*='message']"
            if not await self.browser_manager.wait_for_element("deepseek", input_selector):
                return {"error": "Input field not found"}
            
            # Type the message
            await self.browser_manager.type_text("deepseek", input_selector, message)
            
            # Click send button
            send_selector = "button[type='submit']"
            await self.browser_manager.click_element("deepseek", send_selector)
            
            # Wait for response
            await asyncio.sleep(5)
            
            # Get response content
            response_selector = ".message-content"
            await self.browser_manager.wait_for_element("deepseek", response_selector, 30000)
            
            content = await self.browser_manager.get_page_content("deepseek")
            
            # Extract response
            response_match = re.search(r'<div class="message-content">(.*?)</div>', content, re.DOTALL)
            response_text = response_match.group(1) if response_match else "Response not found"
            
            return {
                "service": "deepseek",
                "response": response_text,
                "method": "web",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": f"DeepSeek web interaction failed: {e}"}
    
    async def send_message(self, service_name: str, message: str, 
                          system_prompt: str = None, prefer_api: bool = True) -> Dict[str, Any]:
        """Send message to a specific AI service, preferring API over web scraping"""
        try:
            # Add to conversation history
            if service_name not in self.conversation_history:
                self.conversation_history[service_name] = []
            
            self.conversation_history[service_name].append({
                "role": "user",
                "content": message,
                "timestamp": datetime.now().isoformat()
            })
            
            # Try API first if preferred and available
            if prefer_api and Config.get_api_key(service_name):
                response = await self.send_message_api(service_name, message, system_prompt)
                if "error" not in response:
                    self.conversation_history[service_name].append({
                        "role": "assistant",
                        "content": response["response"],
                        "timestamp": response["timestamp"]
                    })
                    return response
            
            # Fallback to web scraping
            response = await self.send_message_web(service_name, message)
            if "error" not in response:
                self.conversation_history[service_name].append({
                    "role": "assistant",
                    "content": response["response"],
                    "timestamp": response["timestamp"]
                })
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error sending message to {service_name}: {e}")
            return {
                "service": service_name,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def send_message_all_services(self, message: str, system_prompt: str = None) -> List[Dict[str, Any]]:
        """Send message to all available AI services"""
        tasks = []
        for service_name in Config.AI_SERVICES.keys():
            if Config.is_service_enabled(service_name):
                task = self.send_message(service_name, message, system_prompt)
                tasks.append(task)
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        return responses
    
    def get_conversation_history(self, service_name: str) -> List[Dict[str, Any]]:
        """Get conversation history for a specific service"""
        return self.conversation_history.get(service_name, [])
    
    def clear_conversation_history(self, service_name: str = None):
        """Clear conversation history"""
        if service_name:
            self.conversation_history[service_name] = []
        else:
            self.conversation_history.clear()
    
    async def close(self):
        """Close all resources"""
        try:
            await self.browser_manager.close_all()
            await self.browser_manager.close_playwright()
            self.logger.info("AI Service Manager closed")
        except Exception as e:
            self.logger.error(f"Error closing AI Service Manager: {e}")