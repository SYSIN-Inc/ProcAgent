# Procurement Agent Platform

An end-to-end agentic AI solution for enterprise procurement teams, featuring intelligent purchase request management, supplier analysis, and conversational AI co-pilot capabilities.

## 🎯 Overview

The Procurement Agent Platform automates procurement workflows through an AI-powered co-pilot that helps teams:
- Capture and validate purchase requests with policy-aware suggestions
- Analyze supplier risk and performance using LLM-powered insights
- Automate approval workflows and budget validation
- Provide conversational assistance for procurement questions and recommendations

## 🏗️ Architecture

The platform consists of:
- **Backend API**: FastAPI service with procurement workflows and agentic orchestration
- **Frontend UI**: React/Vite SPA for procurement analysts and approvers
- **Agentic AI**: LangChain-based orchestrator with AWS Bedrock integration
- **Infrastructure**: AWS-ready deployment with Terraform configurations

See [docs/procurement-agent-architecture.md](docs/procurement-agent-architecture.md) for detailed architecture documentation.

## 📁 Project Structure

```
ProcurementAgent/
├── backend/        # FastAPI service, procurement workflows, agent orchestration
│   ├── app/        # Application code
│   │   ├── agent/  # AI agent orchestration (LangChain, Bedrock)
│   │   ├── api/    # REST API routes
│   │   ├── models/ # SQLAlchemy database models
│   │   ├── schemas/# Pydantic request/response schemas
│   │   └── services/# Business logic services
│   ├── Dockerfile
│   ├── requirements.txt
│   └── README.md
├── frontend/       # React/Vite SPA
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/       # React Query hooks
│   │   └── api/         # API client
│   ├── package.json
│   └── README.md
├── infra/          # Infrastructure as Code
│   └── terraform/  # Terraform configurations for AWS
├── docs/           # Documentation
│   ├── procurement-agent-architecture.md
│   └── procurement-agent-deployment.md
└── README.md       # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (optional, for containerized deployment)
- AWS CLI (for AWS deployment)

### Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost/procurement"
export AWS_REGION="us-east-1"
export BEDROCK_MODEL_ID="anthropic.claude-3-haiku-20240307-v1:0"

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`.

### Frontend Setup

```bash
cd frontend
npm install

# Set API endpoint (defaults to http://localhost:8000)
export VITE_API_URL=http://localhost:8000

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:5173`.

## 🐳 Docker Deployment

### Backend

```bash
cd backend
docker build -t procurement-agent-backend:latest .
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host/db" \
  -e AWS_REGION="us-east-1" \
  procurement-agent-backend:latest
```

### Frontend

```bash
cd frontend
docker build -t procurement-agent-frontend:latest .
docker run -p 80:80 \
  -e VITE_API_URL=http://api.example.com \
  procurement-agent-frontend:latest
```

## ☁️ AWS Deployment

For complete AWS deployment instructions, see [docs/procurement-agent-deployment.md](docs/procurement-agent-deployment.md).

### Quick AWS Deploy

1. **Set AWS credentials:**
   ```bash
   export AWS_REGION=us-east-1
   export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
   ```

2. **Deploy infrastructure (Terraform):**
   ```bash
   cd infra/terraform
   terraform init
   terraform plan
   terraform apply
   ```

3. **Build and push Docker images:**
   ```bash
   # Backend
   aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
   docker build -t procurement-backend:latest ./backend
   docker tag procurement-backend:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/procurement-backend:latest
   docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/procurement-backend:latest
   ```

4. **Deploy to App Runner (backend) and Amplify (frontend):**
   - Follow the detailed deployment guide in `docs/procurement-agent-deployment.md`

## 🔧 Configuration

### Backend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `AWS_REGION` | AWS region for Bedrock | `us-east-1` |
| `BEDROCK_MODEL_ID` | Bedrock model identifier | `anthropic.claude-3-haiku-20240307-v1:0` |
| `AWS_ACCESS_KEY_ID` | AWS access key (or use IAM role) | - |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key (or use IAM role) | - |
| `LOG_LEVEL` | Logging level | `INFO` |

### Frontend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | `http://localhost:8000` |

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

- `GET /api/health` - Health check
- `GET /api/procurement/requests` - List purchase requests
- `POST /api/procurement/requests` - Create purchase request
- `GET /api/suppliers` - List suppliers
- `POST /api/agent/chat` - Chat with AI agent

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest tests/
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 📖 Documentation

- [Architecture Documentation](docs/procurement-agent-architecture.md) - System architecture and AWS service mapping
- [Deployment Guide](docs/procurement-agent-deployment.md) - Step-by-step AWS deployment instructions
- [Backend README](backend/README.md) - Backend-specific documentation
- [Frontend README](frontend/README.md) - Frontend-specific documentation

## 🔒 Security

- All API endpoints require authentication (implement JWT/OAuth2)
- Database credentials stored in AWS Secrets Manager
- IAM roles for AWS service access
- CORS configured for frontend domain
- Input validation on all endpoints

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - See LICENSE file for details.

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://react.dev/) - UI library
- [LangChain](https://www.langchain.com/) - LLM orchestration
- [AWS Bedrock](https://aws.amazon.com/bedrock/) - Foundation models
- [Material-UI](https://mui.com/) - React component library

---

**Built for enterprise procurement teams** 🚀
