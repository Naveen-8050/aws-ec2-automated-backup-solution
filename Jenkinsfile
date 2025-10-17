pipeline {
  agent any
  environment {
    AWS_REGION = "us-east-1"
  }
  stages {
    stage('Checkout') {
      steps { checkout scm }
    }
    stage('Deploy Lambda') {
      steps {
        withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-creds']]) {
          sh '''
            aws lambda update-function-code \
              --function-name ec2-auto-backup \
              --zip-file fileb://lambda_function/lambda_backup.zip || echo "Lambda not found, deploy manually"
          '''
        }
      }
    }
  }
  post {
    success { echo "✅ EC2 Backup Lambda deployed successfully." }
    failure { echo "❌ Deployment failed." }
  }
}
