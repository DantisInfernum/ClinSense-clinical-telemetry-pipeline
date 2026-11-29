terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    s3       = "http://127.0.0.1:4566"
    dynamodb = "http://127.0.0.1:4566"
    lambda   = "http://127.0.0.1:4566"
    sns      = "http://127.0.0.1:4566"
    firehose = "http://127.0.0.1:4566"
    iam      = "http://127.0.0.1:4566"
    sts      = "http://127.0.0.1:4566"
  }
}

resource "aws_s3_bucket" "raw" {
  bucket = "clinsense-raw"
}

resource "aws_dynamodb_table" "quente" {
  name         = "clinsense_quente"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "patient_id"
  range_key    = "ts"

  attribute {
    name = "patient_id"
    type = "S"
  }

  attribute {
    name = "ts"
    type = "S"
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }
}

resource "aws_dynamodb_table" "alertas" {
  name         = "clinsense_alertas"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "patient_id"
  range_key    = "ts"

  attribute {
    name = "patient_id"
    type = "S"
  }

  attribute {
    name = "ts"
    type = "S"
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }
}

resource "aws_sns_topic" "alertas" {
  name = "clinsense-alertas"
}

resource "aws_iam_role" "service_role" {
  name = "clinsense-local-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = ["lambda.amazonaws.com", "firehose.amazonaws.com"] }
    }]
  })
}

resource "aws_kinesis_firehose_delivery_stream" "raw_stream" {
  name        = "clinsense-firehose"
  destination = "extended_s3"

  extended_s3_configuration {
    role_arn            = aws_iam_role.service_role.arn
    bucket_arn          = aws_s3_bucket.raw.arn
    buffering_size      = 1
    buffering_interval  = 10
    prefix              = "year=!{timestamp:yyyy}/month=!{timestamp:MM}/day=!{timestamp:dd}/hour=!{timestamp:HH}/"
    error_output_prefix = "errors/"
  }
}

data "archive_file" "lambda_zip" {
  type        = "zip"
  source_file = "${path.module}/../lambda/handler.py"
  output_path = "${path.module}/lambda_detector.zip"
}

resource "aws_lambda_function" "detector" {
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  function_name    = "clinsense_detector"
  role             = aws_iam_role.service_role.arn
  handler          = "handler.handler"
  runtime          = "python3.12"

  environment {
    variables = {
      SNS_TOPIC_ARN      = aws_sns_topic.alertas.arn
      BPM_MAX_THRESHOLD  = "110"
      BPM_MIN_THRESHOLD  = "50"
      SPO2_MIN_THRESHOLD = "92"
    }
  }
}
