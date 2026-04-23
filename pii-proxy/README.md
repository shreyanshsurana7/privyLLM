# PII Proxy

A FastAPI microservice for proxying requests with PII (Personally Identifiable Information) anonymization using Presidio.

## Setup

1. Install dependencies (for local development):
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_lg
   ```

2. Configure environment variables in `.env` file (set LLM_BASE_URL for Ollama or OpenAI API endpoint, and OPENAI_API_KEY if using OpenAI).

## Running

### Local Development
Run the application:
```bash
python main.py
```

Or with uvicorn:
```bash
uvicorn app.main:app --reload
```

### Using Docker Compose
Build and run with Docker Compose:
```bash
docker-compose up --build
```

### Running Tests
Install test dependencies:
```bash
pip install pytest pytest-asyncio
```

Run tests:
```bash
pytest tests/
```

### Evaluation Script
To evaluate the PII protection system:
```bash
python scripts/evaluate_recall.py
```
This script tests 20 sample prompts with PII and calculates leakage rate and restoration success.

### Kubernetes Deployment
Deploy to Kubernetes:
```bash
kubectl apply -f k8s/deployment.yaml
```
Update the image name in the deployment file to match your container registry.

The API will be available at http://localhost:8000

## API Endpoints

- `GET /`: Root endpoint
- `GET /health`: Health check
- `POST /pii/anonymize`: Anonymize PII in text (expects JSON with "text" field)
- `POST /pii/v1/proxy/chat`: Proxy chat requests with PII protection (expects JSON with "text" and optional "model" fields)

## Troubleshooting

- Ensure Redis is running if using Redis features.
- Check that Spacy model is downloaded.
- Verify environment variables are set correctly.
- For LLM queries, ensure the LLM service (Ollama/OpenAI) is running and accessible at the configured BASE_URL.