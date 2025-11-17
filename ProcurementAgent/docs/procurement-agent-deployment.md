## Procurement Agent AWS Deployment Guide

This guide walks through building, packaging, and deploying the Procurement Agent Platform onto AWS using managed services that align with the reference architecture.

### 1. Prerequisites
- AWS CLI v2 configured with an account that has permissions for App Runner, Amplify, RDS, Bedrock, OpenSearch Serverless, S3, EventBridge, SQS, and IAM.
- Docker, Node.js 18+, Python 3.11+, and Terraform (optional) installed locally.
- A Bedrock-enabled region (e.g., `us-east-1`) with access to the target foundation model (Claude 3 Haiku by default).

Set environment variables used throughout the guide:
```bash
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export BACKEND_IMAGE_TAG=procurement-agent-backend:latest
export ECR_REPO_NAME=procurement-agent-backend
export APP_RUNNER_SERVICE_NAME=procurement-agent-api
export AURORA_DB_NAME=procurement
```

### 2. Provision Core Infrastructure
You can provision the baseline using Terraform templates in `procurement_agent/infra/terraform` or execute the CLI steps below.

#### 2.1 Networking and Secrets
1. Create VPC, subnets, and security groups (skip if using existing shared VPC).
2. Store sensitive values (DB credentials, API keys) in AWS Secrets Manager:
   ```bash
   aws secretsmanager create-secret \
     --name procurement/backend/database \
     --secret-string '{"username":"procure_admin","password":"<strong-password>"}'
   ```

#### 2.2 Database (Aurora Serverless v2 - PostgreSQL)
```bash
aws rds create-db-cluster \
  --db-cluster-identifier procurement-aurora-cluster \
  --engine aurora-postgresql \
  --engine-mode serverless \
  --scaling-configuration MinCapacity=0.5,MaxCapacity=4 \
  --master-username procure_admin \
  --master-user-password "<strong-password>" \
  --enable-http-endpoint \
  --db-subnet-group-name <your-db-subnet-group> \
  --vpc-security-group-ids <sg-id>

aws rds create-db-instance \
  --db-instance-identifier procurement-aurora-instance \
  --db-cluster-identifier procurement-aurora-cluster \
  --engine aurora-postgresql \
  --db-instance-class db.serverless
```

Record the cluster endpoint for later use.

#### 2.3 Vendor Knowledge Base (OpenSearch Serverless)
```bash
aws opensearchserverless create-collection \
  --name procurement-vendors \
  --type VECTORSEARCH

aws opensearchserverless create-security-policy \
  --name procurement-vendors-policy \
  --type encryption \
  --policy '{"Rules":[{"ResourceType":"collection","Resource":["collection/procurement-vendors"]}],"AWSOwnedKey":true}'
```

#### 2.4 Bedrock Access
Enable the desired Bedrock model (Claude 3 Haiku) via the AWS Console or CLI:
```bash
aws bedrock update-provisioned-model-throughput \
  --provisioned-model-id anthropic.claude-3-haiku-20240307-v1:0 \
  --desired-model-units 1
```

#### 2.5 Messaging (EventBridge + SQS)
```bash
aws events create-event-bus --name procurement-events
aws sqs create-queue --queue-name procurement-agent-tasks
aws sqs create-queue --queue-name procurement-agent-dlq
```

### 3. Build & Push Backend Container
1. Create ECR repository:
   ```bash
   aws ecr create-repository --repository-name $ECR_REPO_NAME
   ```
2. Authenticate Docker to ECR:
   ```bash
   aws ecr get-login-password --region $AWS_REGION | \
     docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com
   ```
3. Build and push image:
   ```bash
   cd procurement_agent/backend
   docker build -t $BACKEND_IMAGE_TAG .
   docker tag $BACKEND_IMAGE_TAG ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:latest
   docker push ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:latest
   ```

### 4. Deploy Backend via App Runner
```bash
aws apprunner create-service \
  --service-name $APP_RUNNER_SERVICE_NAME \
  --source-configuration ImageRepository="{
      \"ImageRepositoryType\":\"ECR\",
      \"ImageIdentifier\":\"${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:latest\",
      \"ImageConfiguration\":{
          \"Port\":\"8080\",
          \"RuntimeEnvironmentVariables\":[
              {\"Name\":\"DATABASE_URL\",\"Value\":\"postgresql+asyncpg://procure_admin:<password>@<aurora-endpoint>:5432/${AURORA_DB_NAME}\"},
              {\"Name\":\"AWS_REGION\",\"Value\":\"${AWS_REGION}\"},
              {\"Name\":\"BEDROCK_MODEL_ID\",\"Value\":\"anthropic.claude-3-haiku-20240307-v1:0\"},
              {\"Name\":\"APP_ENV\",\"Value\":\"prod\"}
          ]
      }
  }" \
  --instance-configuration Cpu=1 vCpu,Memory=2 GB \
  --health-check-configuration Path="/api/health"
```

Attach an IAM role to App Runner with permissions for Secrets Manager, SQS, EventBridge, Bedrock, and OpenSearch. Enable VPC connectors if Aurora is in private subnets.

### 5. Deploy Frontend via Amplify Hosting
1. Build static assets:
   ```bash
   cd procurement_agent/frontend
   npm install
   npm run build
   ```
2. Initialize Amplify app (using Amplify Hosting or S3 + CloudFront):
   ```bash
   aws amplify create-app --name procurement-agent-portal
   aws amplify create-branch --app-id <app-id> --branch-name main
   aws amplify start-job \
     --app-id <app-id> \
     --branch-name main \
     --job-type RELEASE \
     --job-configuration "{\"buildCommand\":\"npm ci && npm run build\",\"baseDirectory\":\"dist\",\"artifactPaths\":[\"dist\"]}"
   ```
3. Set Amplify environment variable `VITE_API_URL` to the App Runner HTTPS endpoint.

### 6. Configure Observability
- Enable CloudWatch logging for App Runner service.
- Create CloudWatch dashboards for latency, error rate, and DB connections.
- Deploy AWS Distro for OpenTelemetry (ADOT) collector if using EKS/Fargate variant.
- Export agent conversation logs to OpenSearch for auditing.

### 7. Continuous Delivery Pipeline (Optional)
- Use GitHub Actions workflow to automate tests, Docker build, image scan (Trivy), ECR push, and App Runner deployment.
- Store CI secrets in GitHub OIDC + IAM Role or AWS CodePipeline cross-account role.

### 8. Post-Deployment Tasks
1. Seed initial suppliers and requests via API or database migration script.
2. Configure Cognito User Pool and update backend with JWKS URL / audience.
3. Run canary tests (synthetic transactions) using CloudWatch Synthetics or k6.
4. Implement automated backup policy for Aurora and retention policies for S3 assets.

### 9. Terraform Reference
`procurement_agent/infra/terraform` includes a composable Terraform stack with the following modules:
- `networking` – VPC, subnets, security groups, VPC endpoints.
- `database` – Aurora Serverless cluster, parameter groups, secrets.
- `app_runner` – ECR repository, service, IAM roles.
- `amplify` – Amplify app, branch, environment variables.
- `observability` – CloudWatch dashboards, alarms, log groups.

Use the sample `terraform.tfvars` to provide domain-specific values and run:
```bash
cd procurement_agent/infra/terraform
terraform init
terraform plan
terraform apply
```

### 10. Rollback & Recovery
- Maintain versioned Docker images and Amplify artifacts for quick rollback.
- Use App Runner deployment rollback command if health check fails.
- Enable point-in-time recovery on Aurora cluster.
- Configure SQS DLQ alarms to detect agent orchestration failures.

By following these steps you can operate the Procurement Agent Platform in production on AWS with enterprise-grade security, observability, and scalability.

