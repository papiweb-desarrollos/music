# 🤖 AI Agent Browser System

Sistema inteligente para interactuar con múltiples servicios de IA a través de APIs y web scraping automatizado.

## 🌟 Características Principales

- **Multi-Servicio**: Soporte para ChatGPT, Claude, Gemini y DeepSeek
- **Doble Método**: Conexión vía API (preferida) y web scraping (respaldo)
- **Interfaz Web**: Dashboard moderno y responsive
- **CLI Interactivo**: Interfaz de línea de comandos completa
- **API REST**: Endpoints para integración con otros sistemas
- **Detección Automática**: Evita detección de bots
- **Historial de Conversaciones**: Mantiene conversaciones por servicio
- **Configuración Flexible**: Variables de entorno para personalización

## 🚀 Servicios Soportados

| Servicio | API | Web Scraping | Estado |
|----------|-----|---------------|---------|
| **ChatGPT** | ✅ OpenAI API | ✅ chat.openai.com | Activo |
| **Claude** | ✅ Anthropic API | ✅ claude.ai | Activo |
| **Gemini** | ✅ Google API | ✅ gemini.google.com | Activo |
| **DeepSeek** | ✅ DeepSeek API | ✅ chat.deepseek.com | Activo |

## 📋 Requisitos del Sistema

- Python 3.8+
- Chrome/Chromium browser
- Conexión a internet
- API keys (opcionales, para mejor rendimiento)

## 🛠️ Instalación

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd ai-agent-browser-system
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate     # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Instalar navegadores
```bash
# Instalar Playwright browsers
playwright install chromium

# O usar Selenium (ChromeDriver se descarga automáticamente)
```

### 5. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus API keys
```

## ⚙️ Configuración

### Variables de Entorno Principales

```bash
# API Keys (recomendado para mejor rendimiento)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
DEEPSEEK_API_KEY=...

# Configuración del navegador
BROWSER_HEADLESS=false
BROWSER_TIMEOUT=30000

# Configuración del servidor
HOST=0.0.0.0
PORT=8000
DEBUG=false
```

### Obtener API Keys

- **OpenAI**: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- **Anthropic**: [https://console.anthropic.com/](https://console.anthropic.com/)
- **Google**: [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
- **DeepSeek**: [https://platform.deepseek.com/](https://platform.deepseek.com/)

## 🚀 Uso

### Interfaz Web (Recomendado)

```bash
python api_server.py
```

Abrir navegador en: `http://localhost:8000`

### Interfaz de Línea de Comandos

```bash
# Modo interactivo
python cli_client.py

# Enviar mensaje específico
python cli_client.py -m "Hola, ¿cómo estás?" -s chatgpt

# Enviar a todos los servicios
python cli_client.py -m "Explica la IA" -s all
```

### API REST

```bash
# Enviar mensaje a un servicio
curl -X POST "http://localhost:8000/api/send-message" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hola", "service_name": "chatgpt"}'

# Enviar a todos los servicios
curl -X POST "http://localhost:8000/api/send-all-services" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hola a todos"}'

# Ver estado de servicios
curl "http://localhost:8000/api/status"
```

## 🔧 Arquitectura del Sistema

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Interface │    │   CLI Client     │    │   REST API      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌──────────────────┐
                    │ AI Service Mgr   │
                    └──────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Browser Mgr   │    │   API Clients    │    │   Web Scraping  │
│  (Playwright)   │    │  (OpenAI, etc.)  │    │  (Fallback)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 📁 Estructura del Proyecto

```
ai-agent-browser-system/
├── config.py              # Configuración del sistema
├── browser_manager.py     # Gestor de navegadores
├── ai_service_manager.py  # Gestor de servicios de IA
├── api_server.py          # Servidor web FastAPI
├── cli_client.py          # Cliente de línea de comandos
├── requirements.txt       # Dependencias Python
├── .env.example          # Ejemplo de variables de entorno
├── README.md             # Este archivo
└── logs/                 # Logs del sistema
```

## 🎯 Casos de Uso

### 1. Comparación de Respuestas
Enviar la misma pregunta a múltiples servicios para comparar respuestas.

### 2. Respaldo Automático
Si falla la API, automáticamente usa web scraping.

### 3. Integración con Sistemas
Usar la API REST para integrar con aplicaciones existentes.

### 4. Análisis de IA
Estudiar diferencias entre modelos de diferentes proveedores.

## 🔒 Seguridad y Privacidad

- **API Keys**: Se almacenan en variables de entorno
- **Web Scraping**: Respeta robots.txt y límites de rate
- **Datos**: No se almacenan conversaciones permanentemente
- **Conexiones**: HTTPS para todas las comunicaciones

## 🚨 Limitaciones

- **Web Scraping**: Puede fallar si cambian las interfaces
- **Rate Limits**: Las APIs tienen límites de uso
- **Detección**: Algunos sitios pueden detectar automatización
- **Legal**: Respetar términos de servicio de cada plataforma

## 🐛 Solución de Problemas

### Error: "Chrome not found"
```bash
# Instalar Chrome/Chromium
sudo apt install chromium-browser  # Ubuntu/Debian
brew install chromium              # macOS
```

### Error: "API key invalid"
- Verificar que las variables de entorno estén configuradas
- Comprobar que las API keys sean válidas
- El sistema automáticamente usará web scraping como respaldo

### Error: "Element not found"
- Los selectores web pueden cambiar
- Verificar que el servicio esté funcionando
- Revisar logs para más detalles

## 🤝 Contribuir

1. Fork el proyecto
2. Crear rama para feature (`git checkout -b feature/AmazingFeature`)
3. Commit cambios (`git commit -m 'Add AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 🙏 Agradecimientos

- **OpenAI** por ChatGPT
- **Anthropic** por Claude
- **Google** por Gemini
- **DeepSeek** por su modelo de IA
- **FastAPI** por el framework web
- **Playwright** y **Selenium** por la automatización de navegadores

## 📞 Soporte

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Wiki**: [Documentación detallada](https://github.com/your-repo/wiki)

---

**⭐ Si este proyecto te es útil, ¡dale una estrella en GitHub!**

