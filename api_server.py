import asyncio
import logging
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from pydantic import BaseModel
import uvicorn
from config import Config
from ai_service_manager import AIServiceManager

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Agent Browser System",
    description="Sistema inteligente para interactuar con múltiples servicios de IA",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI Service Manager
ai_manager = AIServiceManager()

# Pydantic models for request/response
class MessageRequest(BaseModel):
    message: str
    service_name: Optional[str] = None
    system_prompt: Optional[str] = None
    prefer_api: bool = True

class ServiceStatus(BaseModel):
    service_name: str
    enabled: bool
    api_available: bool
    web_available: bool

class ConversationHistory(BaseModel):
    service_name: str
    messages: List[Dict[str, Any]]

@app.on_event("startup")
async def startup_event():
    """Initialize the system on startup"""
    try:
        logger.info("Starting AI Agent Browser System...")
        await ai_manager.init_browsers()
        logger.info("System initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize system: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    try:
        await ai_manager.close()
        logger.info("System shutdown completed")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main HTML interface"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Agent Browser System</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .header { text-align: center; margin-bottom: 30px; }
            .service-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 30px; }
            .service-card { border: 1px solid #ddd; padding: 20px; border-radius: 8px; background: #fafafa; }
            .service-card h3 { margin-top: 0; color: #333; }
            .input-section { margin-bottom: 20px; }
            .input-section textarea { width: 100%; height: 100px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; resize: vertical; }
            .input-section button { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin-right: 10px; }
            .input-section button:hover { background: #0056b3; }
            .response-section { margin-top: 20px; }
            .response-card { background: #f8f9fa; border: 1px solid #e9ecef; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .response-card h4 { margin-top: 0; color: #495057; }
            .status-indicator { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; }
            .status-online { background: #28a745; }
            .status-offline { background: #dc3545; }
            .loading { opacity: 0.6; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 AI Agent Browser System</h1>
                <p>Sistema inteligente para interactuar con múltiples servicios de IA</p>
            </div>
            
            <div class="service-grid">
                <div class="service-card">
                    <h3><span class="status-indicator status-online"></span>ChatGPT</h3>
                    <div class="input-section">
                        <textarea id="chatgpt-input" placeholder="Escribe tu mensaje para ChatGPT..."></textarea>
                        <button onclick="sendMessage('chatgpt')">Enviar</button>
                        <button onclick="clearHistory('chatgpt')">Limpiar</button>
                    </div>
                    <div id="chatgpt-response" class="response-section"></div>
                </div>
                
                <div class="service-card">
                    <h3><span class="status-indicator status-online"></span>Claude</h3>
                    <div class="input-section">
                        <textarea id="claude-input" placeholder="Escribe tu mensaje para Claude..."></textarea>
                        <button onclick="sendMessage('claude')">Enviar</button>
                        <button onclick="clearHistory('claude')">Limpiar</button>
                    </div>
                    <div id="claude-response" class="response-section"></div>
                </div>
                
                <div class="service-card">
                    <h3><span class="status-indicator status-online"></span>Gemini</h3>
                    <div class="input-section">
                        <textarea id="gemini-input" placeholder="Escribe tu mensaje para Gemini..."></textarea>
                        <button onclick="sendMessage('gemini')">Enviar</button>
                        <button onclick="clearHistory('gemini')">Limpiar</button>
                    </div>
                    <div id="gemini-response" class="response-section"></div>
                </div>
                
                <div class="service-card">
                    <h3><span class="status-indicator status-online"></span>DeepSeek</h3>
                    <div class="input-section">
                        <textarea id="deepseek-input" placeholder="Escribe tu mensaje para DeepSeek..."></textarea>
                        <button onclick="sendMessage('deepseek')">Enviar</button>
                        <button onclick="clearHistory('deepseek')">Limpiar</button>
                    </div>
                    <div id="deepseek-response" class="response-section"></div>
                </div>
            </div>
            
            <div class="service-card">
                <h3>📤 Enviar a Todos los Servicios</h3>
                <div class="input-section">
                    <textarea id="all-services-input" placeholder="Escribe tu mensaje para enviar a todos los servicios..."></textarea>
                    <button onclick="sendToAllServices()">Enviar a Todos</button>
                    <button onclick="clearAllHistory()">Limpiar Todo</button>
                </div>
                <div id="all-services-response" class="response-section"></div>
            </div>
        </div>
        
        <script>
            async function sendMessage(serviceName) {
                const input = document.getElementById(serviceName + '-input');
                const responseDiv = document.getElementById(serviceName + '-response');
                const message = input.value.trim();
                
                if (!message) return;
                
                responseDiv.innerHTML = '<div class="response-card loading">Enviando mensaje...</div>';
                
                try {
                    const response = await fetch('/api/send-message', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            message: message,
                            service_name: serviceName
                        })
                    });
                    
                    const result = await response.json();
                    
                    if (result.error) {
                        responseDiv.innerHTML = `<div class="response-card">❌ Error: ${result.error}</div>`;
                    } else {
                        responseDiv.innerHTML = `
                            <div class="response-card">
                                <h4>🤖 ${result.service.toUpperCase()}</h4>
                                <p><strong>Respuesta:</strong> ${result.response}</p>
                                <p><small>Método: ${result.method || 'N/A'} | ${result.timestamp}</small></p>
                            </div>
                        `;
                    }
                    
                    input.value = '';
                    
                } catch (error) {
                    responseDiv.innerHTML = `<div class="response-card">❌ Error de conexión: ${error.message}</div>`;
                }
            }
            
            async function sendToAllServices() {
                const input = document.getElementById('all-services-input');
                const responseDiv = document.getElementById('all-services-response');
                const message = input.value.trim();
                
                if (!message) return;
                
                responseDiv.innerHTML = '<div class="response-card loading">Enviando mensaje a todos los servicios...</div>';
                
                try {
                    const response = await fetch('/api/send-all-services', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: message })
                    });
                    
                    const results = await response.json();
                    
                    let html = '<h4>📡 Respuestas de Todos los Servicios:</h4>';
                    
                    results.forEach(result => {
                        if (result.error) {
                            html += `<div class="response-card">❌ ${result.service}: ${result.error}</div>`;
                        } else {
                            html += `
                                <div class="response-card">
                                    <h4>🤖 ${result.service.toUpperCase()}</h4>
                                    <p><strong>Respuesta:</strong> ${result.response}</p>
                                    <p><small>Método: ${result.method || 'N/A'} | ${result.timestamp}</small></p>
                                </div>
                            `;
                        }
                    });
                    
                    responseDiv.innerHTML = html;
                    input.value = '';
                    
                } catch (error) {
                    responseDiv.innerHTML = `<div class="response-card">❌ Error de conexión: ${error.message}</div>`;
                }
            }
            
            async function clearHistory(serviceName) {
                try {
                    await fetch(`/api/clear-history/${serviceName}`, { method: 'DELETE' });
                    document.getElementById(serviceName + '-response').innerHTML = '';
                } catch (error) {
                    console.error('Error clearing history:', error);
                }
            }
            
            async function clearAllHistory() {
                try {
                    await fetch('/api/clear-all-history', { method: 'DELETE' });
                    document.querySelectorAll('[id$="-response"]').forEach(el => el.innerHTML = '');
                } catch (error) {
                    console.error('Error clearing all history:', error);
                }
            }
        </script>
    </body>
    </html>
    """

@app.get("/api/status")
async def get_status() -> List[ServiceStatus]:
    """Get status of all AI services"""
    try:
        status_list = []
        for service_name, config in Config.AI_SERVICES.items():
            api_available = bool(Config.get_api_key(service_name))
            status_list.append(ServiceStatus(
                service_name=service_name,
                enabled=config.get("enabled", False),
                api_available=api_available,
                web_available=True  # Web scraping is always available
            ))
        return status_list
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/send-message")
async def send_message(request: MessageRequest) -> Dict[str, Any]:
    """Send message to a specific AI service"""
    try:
        if not request.service_name:
            raise HTTPException(status_code=400, detail="service_name is required")
        
        if not Config.is_service_enabled(request.service_name):
            raise HTTPException(status_code=400, detail=f"Service {request.service_name} is not enabled")
        
        response = await ai_manager.send_message(
            service_name=request.service_name,
            message=request.message,
            system_prompt=request.system_prompt,
            prefer_api=request.prefer_api
        )
        
        if "error" in response:
            raise HTTPException(status_code=500, detail=response["error"])
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/send-all-services")
async def send_to_all_services(request: MessageRequest) -> List[Dict[str, Any]]:
    """Send message to all available AI services"""
    try:
        responses = await ai_manager.send_message_all_services(
            message=request.message,
            system_prompt=request.system_prompt
        )
        
        # Filter out exceptions and convert to proper format
        valid_responses = []
        for response in responses:
            if isinstance(response, Exception):
                valid_responses.append({
                    "error": str(response),
                    "timestamp": "N/A"
                })
            else:
                valid_responses.append(response)
        
        return valid_responses
        
    except Exception as e:
        logger.error(f"Error sending to all services: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/conversation/{service_name}")
async def get_conversation_history(service_name: str) -> ConversationHistory:
    """Get conversation history for a specific service"""
    try:
        if not Config.is_service_enabled(service_name):
            raise HTTPException(status_code=400, detail=f"Service {service_name} is not enabled")
        
        messages = ai_manager.get_conversation_history(service_name)
        return ConversationHistory(
            service_name=service_name,
            messages=messages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/clear-history/{service_name}")
async def clear_conversation_history(service_name: str):
    """Clear conversation history for a specific service"""
    try:
        ai_manager.clear_conversation_history(service_name)
        return {"message": f"Conversation history cleared for {service_name}"}
    except Exception as e:
        logger.error(f"Error clearing conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/clear-all-history")
async def clear_all_conversation_history():
    """Clear all conversation history"""
    try:
        ai_manager.clear_conversation_history()
        return {"message": "All conversation history cleared"}
    except Exception as e:
        logger.error(f"Error clearing all conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "N/A"}

if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host=Config.HOST,
        port=Config.PORT,
        reload=Config.DEBUG,
        log_level=Config.LOG_LEVEL.lower()
    )