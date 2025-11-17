## Infrastructure-as-Code

The `terraform` folder contains a starter configuration to provision:
- ECR repository for backend container images.
- IAM role and policy for App Runner access to Bedrock, Secrets Manager, and queues.
- App Runner service wired to the container image and environment variables.

### Usage
1. Build and push the backend container to ECR.
2. Capture the resulting image URI (`ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/repo:tag`).
3. Provide required variables via `terraform.tfvars`:
   ```hcl
   aws_region = "us-east-1"
   app_runner_image_identifier = "123456789012.dkr.ecr.us-east-1.amazonaws.com/procurement-agent-backend:latest"
   database_url = "postgresql+asyncpg://user:pass@host:5432/procurement"
   cors_allow_origins = "https://your-frontend.example.com"
   ```
4. Run Terraform:
   ```bash
   cd procurement_agent/infra/terraform
   terraform init
   terraform apply
   ```

Extend the stack with VPC, Aurora Serverless, OpenSearch, and additional observability resources to match production requirements. Refer to `docs/procurement-agent-deployment.md` for a full checklist.

