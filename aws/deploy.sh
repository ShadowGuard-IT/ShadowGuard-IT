#!/bin/bash
# ShadowGuard AWS Deployment Script

set -e

# Configuration
STACK_NAME="shadowguard-production"
REGION="us-east-1"
ENVIRONMENT="production"

echo "🚀 ShadowGuard AWS Deployment"
echo "=============================="

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Install: https://aws.amazon.com/cli/"
    exit 1
fi

# Check credentials
echo "✓ Checking AWS credentials..."
aws sts get-caller-identity > /dev/null || {
    echo "❌ AWS credentials not configured"
    exit 1
}

# Get parameters
read -p "Enter Supabase URL: " SUPABASE_URL
read -sp "Enter Supabase Service Key: " SUPABASE_KEY
echo
read -sp "Enter Agent Token: " AGENT_TOKEN
echo

# Deploy CloudFormation stack
echo "📦 Deploying CloudFormation stack..."
aws cloudformation deploy \
    --template-file cloudformation-template.yaml \
    --stack-name $STACK_NAME \
    --parameter-overrides \
        EnvironmentName=$ENVIRONMENT \
        SupabaseURL=$SUPABASE_URL \
        SupabaseServiceKey=$SUPABASE_KEY \
        AgentToken=$AGENT_TOKEN \
    --capabilities CAPABILITY_IAM \
    --region $REGION

# Get outputs
echo "📋 Getting stack outputs..."
ECR_URI=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`ECRRepositoryURI`].OutputValue' \
    --output text \
    --region $REGION)

ALB_DNS=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`ALBEndpoint`].OutputValue' \
    --output text \
    --region $REGION)

BUCKET_NAME=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`FrontendBucketName`].OutputValue' \
    --output text \
    --region $REGION)

echo "✓ ECR Repository: $ECR_URI"
echo "✓ ALB Endpoint: $ALB_DNS"
echo "✓ S3 Bucket: $BUCKET_NAME"

# Build and push Docker image
echo "🐳 Building Docker image..."
cd ../backend
docker build -t shadowguard-backend .

echo "📤 Pushing to ECR..."
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR_URI
docker tag shadowguard-backend:latest $ECR_URI:latest
docker push $ECR_URI:latest

# Create ECS service
echo "🚢 Creating ECS service..."
CLUSTER_NAME="${ENVIRONMENT}-cluster"
SERVICE_NAME="shadowguard-backend-service"
TARGET_GROUP_ARN=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs[?OutputKey==`TargetGroupArn`].OutputValue' \
    --output text \
    --region $REGION)

# Register task definition
TASK_DEF=$(aws ecs register-task-definition \
    --cli-input-json file://../aws/ecs-task-definition.json \
    --region $REGION \
    --query 'taskDefinition.taskDefinitionArn' \
    --output text)

# Create service
aws ecs create-service \
    --cluster $CLUSTER_NAME \
    --service-name $SERVICE_NAME \
    --task-definition $TASK_DEF \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
    --load-balancers "targetGroupArn=$TARGET_GROUP_ARN,containerName=shadowguard-backend,containerPort=8000" \
    --region $REGION || echo "Service may already exist"

# Build and deploy frontend
echo "🎨 Building frontend..."
cd ../shadowguard-main/shadowguard-main
echo "VITE_API_URL=https://$ALB_DNS/api" > .env
npm install
npm run build

echo "📤 Deploying to S3..."
aws s3 sync dist/ s3://$BUCKET_NAME --delete --region $REGION

echo ""
echo "✅ Deployment Complete!"
echo "=============================="
echo "Backend API: https://$ALB_DNS"
echo "Frontend: http://$BUCKET_NAME.s3-website-$REGION.amazonaws.com"
echo ""
echo "Next steps:"
echo "1. Configure custom domain in Route 53"
echo "2. Setup CloudFront for frontend"
echo "3. Add SSL certificate"
echo "4. Deploy agents to endpoints"
