############################################################
# Cloud Security Posture Management (CSPM) - Terraform Demo
# Provider: AWS
# Region: us-east-1
############################################################

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  required_version = ">= 1.4.0"
}

provider "aws" {
  region = "us-east-1"
}

############################################################
# 1️⃣ S3 Bucket for Storing CSPM Reports
############################################################

resource "aws_s3_bucket" "public_bucket" {
  bucket = "my-public-cspm-bucket"

  tags = {
    Name        = "CSPM-Report-Bucket"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}

# Ownership control — replaces deprecated ACLs
resource "aws_s3_bucket_ownership_controls" "ownership" {
  bucket = aws_s3_bucket.public_bucket.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

# Versioning for report tracking
resource "aws_s3_bucket_versioning" "versioning" {
  bucket = aws_s3_bucket.public_bucket.id

  versioning_configuration {
    status = "Enabled"
  }
}

############################################################
# 2️⃣ AWS Config - Enables Resource Configuration Recording
############################################################

# Delivery channel S3 bucket (Config stores snapshots here)
resource "aws_s3_bucket" "config_bucket" {
  bucket = "cspm-config-bucket-demo"

  tags = {
    Name        = "CSPM-Config-Bucket"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}

# AWS Config recorder
resource "aws_config_configuration_recorder" "recorder" {
  name     = "cspm-recorder"
  role_arn = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/service-role/aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig"

  recording_group {
    all_supported = true
  }
}

# AWS Config delivery channel
resource "aws_config_delivery_channel" "delivery_channel" {
  name           = "cspm-delivery"
  s3_bucket_name = aws_s3_bucket.config_bucket.bucket
  depends_on     = [aws_config_configuration_recorder.recorder]
}

# Start the recorder
resource "aws_config_configuration_recorder_status" "recorder_status" {
  name       = aws_config_configuration_recorder.recorder.name
  is_enabled = true
  depends_on = [aws_config_delivery_channel.delivery_channel]
}

############################################################
# 3️⃣ AWS Security Hub - Centralized Security Findings
############################################################

resource "aws_securityhub_account" "securityhub" {
  depends_on = [aws_config_configuration_recorder_status.recorder_status]
}

# Enable foundational CIS benchmark controls
resource "aws_securityhub_standards_subscription" "cis_benchmark" {
  standards_arn = "arn:aws:securityhub:us-east-1::standards/cis-aws-foundations-benchmark/v/1.2.0"
  depends_on    = [aws_securityhub_account.securityhub]
}

############################################################
# 4️⃣ Data Source for Dynamic Account ID (used above)
############################################################

data "aws_caller_identity" "current" {}

############################################################
# 5️⃣ Outputs
############################################################

output "report_bucket_name" {
  description = "S3 bucket for CSPM reports"
  value       = aws_s3_bucket.public_bucket.bucket
}

output "config_bucket_name" {
  description = "S3 bucket for AWS Config snapshots"
  value       = aws_s3_bucket.config_bucket.bucket
}

output "securityhub_status" {
  description = "AWS Security Hub account enabled"
  value       = aws_securityhub_account.securityhub.id
}
