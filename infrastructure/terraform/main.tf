provider "aws" {
  region = var.region
}

resource "aws_iam_role" "lambda_backup_role" {
  name = "lambda_backup_role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

data "aws_iam_policy_document" "lambda_assume" {
  statement {
    effect = "Allow"
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
    actions = ["sts:AssumeRole"]
  }
}

resource "aws_lambda_function" "backup_lambda" {
  function_name = "ec2-automated-backup"
  role          = aws_iam_role.lambda_backup_role.arn
  handler       = "lambda_backup.lambda_handler"
  runtime       = "python3.9"
  filename      = "${path.module}/../../lambda_function/lambda_backup.zip"
  timeout       = 300
  environment {
    variables = {
      RETENTION_DAYS = "7"
    }
  }
}

resource "aws_cloudwatch_event_rule" "backup_rule" {
  schedule_expression = "rate(1 day)"
}

resource "aws_cloudwatch_event_target" "backup_target" {
  rule      = aws_cloudwatch_event_rule.backup_rule.name
  target_id = "BackupLambda"
  arn       = aws_lambda_function.backup_lambda.arn
}

resource "aws_lambda_permission" "allow_cloudwatch" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.backup_lambda.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.backup_rule.arn
}
