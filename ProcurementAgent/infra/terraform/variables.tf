variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Human friendly application name"
  type        = string
  default     = "procurement-agent"
}

variable "app_runner_image_identifier" {
  description = "Full ECR image identifier (ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/repository:tag)"
  type        = string
}

variable "app_runner_cpu" {
  description = "CPU for App Runner instance"
  type        = number
  default     = 1024
}

variable "app_runner_memory" {
  description = "Memory in MB for App Runner instance"
  type        = number
  default     = 2048
}

variable "database_url" {
  description = "SQLAlchemy compatible database URL (Secrets Manager recommended)"
  type        = string
}

variable "bedrock_model_id" {
  description = "Bedrock model identifier for the agent orchestration"
  type        = string
  default     = "anthropic.claude-3-haiku-20240307-v1:0"
}

variable "cors_allow_origins" {
  description = "Comma separated list of allowed origins for CORS"
  type        = string
  default     = "*"
}

