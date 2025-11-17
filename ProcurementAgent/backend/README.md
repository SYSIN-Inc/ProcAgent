## Procurement Agent Backend

### Overview
The backend is a FastAPI service that delivers procurement workflow APIs and an agentic orchestration layer backed by AWS Bedrock (or a local mock). It exposes endpoints for purchase requests, supplier management, and conversational agent interactions.

### Key Features
- REST APIs for purchase request lifecycle, approvals, and supplier catalogs.
- Agent chat endpoint that orchestrates context gathering and LLM prompts.
- SQLModel data layer ready for Aurora PostgreSQL or SQLite in local dev.
- Configuration via environment variables with `.env` support.
- Optional AWS Bedrock integration with a deterministic mock fallback.

### Running Locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The service runs on `http://localhost:8000` by default. Open `http://localhost:8000/docs` for interactive API docs.

### Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite+aiosqlite:///./procurement.db` |
| `AWS_REGION` | AWS region for Bedrock | `us-east-1` |
| `BEDROCK_MODEL_ID` | Bedrock model identifier | `anthropic.claude-3-haiku-20240307-v1:0` |
| `CORS_ALLOW_ORIGINS` | Comma-separated list of allowed origins | `*` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Docker
```bash
docker build -t procurement-agent-backend .
docker run -p 8080:8080 procurement-agent-backend
```

### Testing Bedrock Locally
- Ensure valid AWS credentials are available (`aws configure` or environment variables).
- Set `BEDROCK_MODEL_ID` to the desired foundation model.
- If Bedrock is not available, the mock client returns deterministic text for testing.

