# 🩸 Eri - Blood Donation Awareness Chat

An empathetic AI-powered chatbot to educate and motivate people about blood donation in Brazil.

## Features

- ✅ Educational information about blood donation
- ✅ Pre-screening guidance (non-clinical)
- ✅ Myth-busting about donation
- ✅ Safety filters and medical guardrails
- ✅ Motivational messaging
- ✅ Session management with conversation history

## Architecture

Built with:
- **FastAPI**: Modern web framework
- **Haystack 2.x**: LLM orchestration
- **Ollama**: LLM provider
- **Pydantic**: Data validation

## Installation

### Using Docker (Recommended)
```bash
docker-compose up -d
```

### Manual Installation
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
uvicorn app.main:app --reload
```

## API Endpoints

### Send Message
```http
POST /chat/message
Content-Type: application/json

{
  "message": "Posso doar sangue se tenho tatuagem?",
  "session_id": "optional-session-id",
  "history": []
}
```

### Clear Session
```http
DELETE /chat/session/{session_id}
```

### Health Check
```http
GET /chat/health
```

## Configuration

Environment variables (create `.env` file):
```env
OLLAMA_BASE_URL=http://172.18.9.180:11434
OLLAMA_MODEL=gpt-oss:20b
TEMPERATURE=0.7
MAX_TOKENS=500
LOG_LEVEL=INFO
```
