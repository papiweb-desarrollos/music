# AI Gateway (OpenAI-compatible)

Unified API gateway that connects to OpenAI (ChatGPT), Anthropic (Claude), Google (Gemini) and DeepSeek. Exposes an OpenAI-compatible endpoint `/v1/chat/completions` and a simple browser tool.

## Setup

1. Copy env:

```bash
cp .env.example .env
# fill API keys
```

2. Install and run:

```bash
npm install
npm run dev
```

Server listens on `http://localhost:${PORT:-8787}`.

## OpenAI-compatible endpoint

POST `/v1/chat/completions` with the standard OpenAI body. The `model` selects provider:
- `gpt-*` → OpenAI
- `claude-*` or `anthropic:...` → Anthropic
- `gemini-*` or `google:...` → Google Gemini
- `deepseek-*` or `deepseek:...` → DeepSeek

You can also use `provider:model` form, e.g. `anthropic:claude-3-5-sonnet`.

## Browser tool (pre-fetch)

If you add URLs in the last user message and pass query `?tools=browser`, the server will fetch pages, extract text, and inject a tool summary into the conversation before calling the model.

## Example

```bash
curl -s http://localhost:8787/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role":"user","content":"Resume this page: https://example.com"}
    ]
  }'
```

## Notes
- Streaming is not enabled in this minimal version.
- This service aims to emulate OpenAI responses across providers.