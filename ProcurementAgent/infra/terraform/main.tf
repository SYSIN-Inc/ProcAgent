resource "aws_ecr_repository" "backend" {
  name                 = "${var.app_name}-backend"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ecr_lifecycle_policy" "backend" {
  repository = aws_ecr_repository.backend.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep last 10 images"
        selection = {
          tagStatus     = "any"
          countType     = "imageCountMoreThan"
          countNumber   = 10
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

data "aws_iam_policy_document" "apprunner_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["apprunner.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "apprunner_service" {
  name               = "${var.app_name}-apprunner-role"
  assume_role_policy = data.aws_iam_policy_document.apprunner_assume_role.json
}

data "aws_iam_policy_document" "apprunner_permissions" {
  statement {
    effect = "Allow"
    actions = [
      "secretsmanager:GetSecretValue",
      "bedrock:InvokeModel",
      "sqs:SendMessage",
      "sqs:ReceiveMessage",
      "sqs:DeleteMessage",
      "sqs:GetQueueAttributes",
      "events:PutEvents",
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]

    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "apprunner_policy" {
  name   = "${var.app_name}-apprunner-policy"
  role   = aws_iam_role.apprunner_service.id
  policy = data.aws_iam_policy_document.apprunner_permissions.json
}

resource "aws_apprunner_service" "backend" {
  service_name = "${var.app_name}-api"

  source_configuration {
    image_repository {
      image_repository_type = "ECR"
      image_identifier      = var.app_runner_image_identifier

      image_configuration {
        port = "8080"

        runtime_environment_variables = {
          APP_ENV            = "prod"
          DATABASE_URL       = var.database_url
          BEDROCK_MODEL_ID   = var.bedrock_model_id
          CORS_ALLOW_ORIGINS = var.cors_allow_origins
        }
      }
    }

    auto_deployments_enabled = true
  }

  instance_configuration {
    cpu    = var.app_runner_cpu
    memory = var.app_runner_memory
  }

  health_check_configuration {
    protocol = "HTTP"
    path     = "/api/health"
  }

  observability_configuration {
    observability_enabled = true
  }

  service_role_arn = aws_iam_role.apprunner_service.arn
}

