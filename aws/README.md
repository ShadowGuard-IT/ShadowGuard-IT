# AWS Deployment Files

## Quick Deploy

**One-command deployment:**
```bash
cd aws
chmod +x deploy.sh
./deploy.sh
```

This will:
1. Create VPC, subnets, security groups
2. Deploy ECS cluster with Fargate
3. Setup Application Load Balancer
4. Create ECR repository
5. Build and push Docker image
6. Deploy frontend to S3
7. Configure secrets in Secrets Manager

---

## Manual Deployment

### 1. Deploy Infrastructure

```bash
aws cloudformation deploy \
  --template-file cloudformation-template.yaml \
  --stack-name shadowguard-production \
  --parameter-overrides \
      EnvironmentName=production \
      SupabaseURL=https://your-project.supabase.co \
      SupabaseServiceKey=your_key \
      AgentToken=your_token \
  --capabilities CAPABILITY_IAM \
  --region us-east-1
```

### 2. Build and Push Docker Image

```bash
# Get ECR URI
ECR_URI=$(aws cloudformation describe-stacks \
  --stack-name shadowguard-production \
  --query 'Stacks[0].Outputs[?OutputKey==`ECRRepositoryURI`].OutputValue' \
  --output text)

# Build
cd ../backend
docker build -t shadowguard-backend .

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin $ECR_URI

# Push
docker tag shadowguard-backend:latest $ECR_URI:latest
docker push $ECR_URI:latest
```

### 3. Create ECS Service

```bash
# Update task definition with your account ID and region
# Then register it
aws ecs register-task-definition \
  --cli-input-json file://ecs-task-definition.json

# Create service (update subnet and security group IDs)
aws ecs create-service \
  --cluster production-cluster \
  --service-name shadowguard-backend-service \
  --task-definition shadowguard-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:...,containerName=shadowguard-backend,containerPort=8000"
```

### 4. Deploy Frontend

```bash
cd ../shadowguard-main/shadowguard-main

# Build
echo "VITE_API_URL=https://your-alb-dns.amazonaws.com/api" > .env
npm install
npm run build

# Deploy to S3
aws s3 sync dist/ s3://production-shadowguard-frontend --delete
```

---

## GitHub Actions Setup

### Required Secrets

Add these to GitHub repository secrets:

```
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
VITE_API_URL=https://api.shadowguard.com/api
S3_BUCKET_NAME=production-shadowguard-frontend
CLOUDFRONT_DISTRIBUTION_ID=E123456 (optional)
```

### Trigger Deployment

```bash
git push origin main
```

Or manually trigger from GitHub Actions tab.

---

## Files Overview

| File | Purpose |
|------|---------|
| `cloudformation-template.yaml` | Complete AWS infrastructure |
| `ecs-task-definition.json` | ECS Fargate task configuration |
| `deploy.sh` | Automated deployment script |
| `../backend/Dockerfile` | Backend container image |
| `../.github/workflows/deploy.yml` | CI/CD pipeline |

---

## Architecture

```
Internet
    │
    ▼
CloudFront (CDN)
    │
    ├──▶ S3 (Frontend)
    │
    └──▶ ALB (Load Balancer)
            │
            ▼
        ECS Fargate (Backend)
            │
            ▼
        Supabase (Database)
```

---

## Cost Estimate

**Monthly costs (approximate):**
- ECS Fargate (2 tasks): $30
- ALB: $20
- S3 + CloudFront: $10
- Secrets Manager: $1
- CloudWatch Logs: $5
- **Total: ~$66/month**

*Scales with usage. Add RDS if not using Supabase.*

---

## Troubleshooting

**Stack creation failed:**
```bash
aws cloudformation describe-stack-events \
  --stack-name shadowguard-production \
  --max-items 10
```

**ECS tasks not starting:**
```bash
aws ecs describe-tasks \
  --cluster production-cluster \
  --tasks task-id
```

**View logs:**
```bash
aws logs tail /ecs/production-backend --follow
```

---

## Cleanup

**Delete everything:**
```bash
# Delete ECS service
aws ecs delete-service \
  --cluster production-cluster \
  --service shadowguard-backend-service \
  --force

# Empty S3 bucket
aws s3 rm s3://production-shadowguard-frontend --recursive

# Delete stack
aws cloudformation delete-stack \
  --stack-name shadowguard-production
```
