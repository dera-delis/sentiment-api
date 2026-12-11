# Sentiment Analysis API

[![Vercel](https://img.shields.io/badge/deploy-Vercel-000000?logo=vercel)](https://sentiment-api-phi-livid.vercel.app)
![Python](https://img.shields.io/badge/python-3.11-3776AB)

Production-grade FastAPI microservice for sentiment analysis powered by
`distilbert-base-uncased-finetuned-sst-2-english` (via Hugging Face Inference API) with
a built-in VADER fallback, deployed on Vercel.

## Tech Stack
- FastAPI (Python 3.11)
- Vercel Serverless Functions
- Hugging Face Inference API (`distilbert-base-uncased-finetuned-sst-2-english`) + VADER fallback
- Pydantic
- Uvicorn
- Docker + docker-compose
- pytest

## API

`POST /analyze`

Request:
```json
{
  "text": "I love this product"
}
```

Response:
```json
{
  "label": "positive",
  "confidence": 0.9821
}
```

Rules:
- `label`: `positive`, `negative`, or `neutral`
- `confidence`: float between 0 and 1
- Empty or whitespace-only text returns 422

`GET /health` → `{ "status": "ok" }`

## Production
- Base URL: [https://sentiment-api-phi-livid.vercel.app](https://sentiment-api-phi-livid.vercel.app)
- Docs: [https://sentiment-api-phi-livid.vercel.app/docs](https://sentiment-api-phi-livid.vercel.app/docs)

## Local Run
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Docker
```bash
docker build -t sentiment-api .
docker run -p 8000:8000 sentiment-api
```

Using docker-compose:
```bash
docker-compose up --build
```

## Testing
```bash
pytest
```

## Why This Matters
This project demonstrates real model integration, clean API design, deterministic
inference, and production-ready packaging—exactly the skill set expected from an
AI-capable backend engineer.

