terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

variable "aws_region" {
  description = "AWS region for a future Lambda/API Gateway deployment."
  type        = string
  default     = "us-east-1"
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project     = "cloudops-ai-incident-copilot"
      Environment = "portfolio"
      ManagedBy   = "terraform"
    }
  }
}

# Intentionally no resources: add Lambda, API Gateway, and IAM modules only after
# reviewing least-privilege requirements and a terraform plan in your own AWS account.

