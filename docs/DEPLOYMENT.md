# AWS Production Deployment Guide

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         AWS Cloud                            │
│                                                              │
│  ┌──────────────┐         ┌──────────────┐                 │
│  │  CloudFront  │────────▶│   S3 Bucket  │                 │
│  │   (CDN)      │         │  (Frontend)  │                 │
│  └──────────────┘         └──────────────┘                 │
│         │                                                    │
│         │                                                    │
│  ┌──────▼───────┐         ┌──────────────┐                 │
│  │     ALB      │────────▶│   ECS/Fargate│                 │
│  │ (Load Bal.)  │         │   (Backend)  │                 │
│  └──────────────┘         └──────┬───────┘                 │
│                                   │                          │
│                            ┌──────▼───────┐                 │
│                            │   RDS/Aurora │                 │
│                            │ (PostgreSQL) │                 │
│                            └──────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

- AWS Account with admin access
- AWS CLI configured
- Docker installed
- Domain name (optional but recommended)

---

## Step 1: Database Setup (RDS)

### Option A: Use Supabase (Recommended for Quick Start)

Already configured - no changes needed.

### Option B: AWS RDS PostgreSQL

**Create RDS Instance:**
```bash
aws rds create-db-instance \
  --db-instance-identifier shadowguard-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.3 \
  --master-username shadowguard \
  --master-user-password YOUR_SECURE_PASSWORD \
  --allocated-storage 20 \
  --vpc-security-group-ids sg-xxxxx \
  --db-subnet-group-name shadowguard-subnet-group \
  --backup-retention-period 7 \
  --publicly-accessible false
```

**Initialize Database:**
```bash
# Connect to RDS
psql -h shadowguard-db.xxxxx.rds.amazonaws.com -U shadowguard -d postgres

# Run schema
\i SUPABASE_SETUP.sql
```

---

## Step 2: Backend Deployment (ECS Fargate)

### Create Docker Image

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main_quick:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and Push:**
```bash
# Build image
docker build -t shadowguard-backend .

# Tag for ECR
docker tag shadowguard-backend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/shadowguard-backend:latest

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Push
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/shadowguard-backend:latest
```

### Create ECS Cluster

```bash
aws ecs create-cluster --cluster-name shadowguard-cluster
```

### Create Task Definition

**task-definition.json:**
```json
{
  "family": "shadowguard-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "shadowguard-backend",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/shadowguard-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "SUPABASE_URL",
          "value": "https://your-project.supabase.co"
        },
        {
          "name": "SUPABASE_SERVICE_KEY",
          "value": "your_service_key"
        },
        {
          "name": "AGENT_TOKEN",
          "value": "your_agent_token"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/shadowguard-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

**Register Task:**
```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

### Create ECS Service

```bash
aws ecs create-service \
  --cluster shadowguard-cluster \
  --service-name shadowguard-backend-service \
  --task-definition shadowguard-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxxxx,subnet-yyyyy],securityGroups=[sg-xxxxx],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789:targetgroup/shadowguard-tg/xxxxx,containerName=shadowguard-backend,containerPort=8000"
```

---

## Step 3: Load Balancer Setup

### Create Application Load Balancer

```bash
aws elbv2 create-load-balancer \
  --name shadowguard-alb \
  --subnets subnet-xxxxx subnet-yyyyy \
  --security-groups sg-xxxxx \
  --scheme internet-facing \
  --type application
```

### Create Target Group

```bash
aws elbv2 create-target-group \
  --name shadowguard-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxxxx \
  --target-type ip \
  --health-check-path /health
```

### Create Listener

```bash
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:us-east-1:123456789:loadbalancer/app/shadowguard-alb/xxxxx \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:us-east-1:123456789:certificate/xxxxx \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789:targetgroup/shadowguard-tg/xxxxx
```

---

## Step 4: Frontend Deployment (S3 + CloudFront)

### Build Frontend

```bash
cd shadowguard-main/shadowguard-main

# Update API URL
echo "VITE_API_URL=https://api.shadowguard.com/api" > .env

# Build
npm run build
```

### Create S3 Bucket

```bash
aws s3 mb s3://shadowguard-frontend

# Enable static website hosting
aws s3 website s3://shadowguard-frontend --index-document index.html --error-document index.html

# Upload build
aws s3 sync dist/ s3://shadowguard-frontend --delete
```

### Create CloudFront Distribution

**distribution-config.json:**
```json
{
  "CallerReference": "shadowguard-frontend-2024",
  "Origins": {
    "Quantity": 1,
    "Items": [
      {
        "Id": "S3-shadowguard-frontend",
        "DomainName": "shadowguard-frontend.s3.amazonaws.com",
        "S3OriginConfig": {
          "OriginAccessIdentity": ""
        }
      }
    ]
  },
  "DefaultCacheBehavior": {
    "TargetOriginId": "S3-shadowguard-frontend",
    "ViewerProtocolPolicy": "redirect-to-https",
    "AllowedMethods": {
      "Quantity": 2,
      "Items": ["GET", "HEAD"]
    },
    "ForwardedValues": {
      "QueryString": false,
      "Cookies": {"Forward": "none"}
    },
    "MinTTL": 0,
    "DefaultTTL": 86400,
    "MaxTTL": 31536000
  },
  "Enabled": true,
  "DefaultRootObject": "index.html"
}
```

```bash
aws cloudfront create-distribution --distribution-config file://distribution-config.json
```

---

## Step 5: DNS Configuration

### Route 53 Setup

```bash
# Create hosted zone
aws route53 create-hosted-zone --name shadowguard.com --caller-reference 2024-01-01

# Create A record for frontend
aws route53 change-resource-record-sets --hosted-zone-id Z123456 --change-batch '{
  "Changes": [{
    "Action": "CREATE",
    "ResourceRecordSet": {
      "Name": "app.shadowguard.com",
      "Type": "A",
      "AliasTarget": {
        "HostedZoneId": "Z2FDTNDATAQYW2",
        "DNSName": "d123456.cloudfront.net",
        "EvaluateTargetHealth": false
      }
    }
  }]
}'

# Create A record for backend
aws route53 change-resource-record-sets --hosted-zone-id Z123456 --change-batch '{
  "Changes": [{
    "Action": "CREATE",
    "ResourceRecordSet": {
      "Name": "api.shadowguard.com",
      "Type": "A",
      "AliasTarget": {
        "HostedZoneId": "Z123456",
        "DNSName": "shadowguard-alb-123456.us-east-1.elb.amazonaws.com",
        "EvaluateTargetHealth": true
      }
    }
  }]
}'
```

---

## Step 6: SSL Certificates

### Request Certificate (ACM)

```bash
# For CloudFront (must be in us-east-1)
aws acm request-certificate \
  --domain-name shadowguard.com \
  --subject-alternative-names *.shadowguard.com \
  --validation-method DNS \
  --region us-east-1

# For ALB (in your region)
aws acm request-certificate \
  --domain-name api.shadowguard.com \
  --validation-method DNS \
  --region us-east-1
```

### Validate Certificate

```bash
# Get validation records
aws acm describe-certificate --certificate-arn arn:aws:acm:us-east-1:123456789:certificate/xxxxx

# Add CNAME records to Route 53 for validation
```

---

## Step 7: Auto Scaling

### Configure ECS Auto Scaling

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/shadowguard-cluster/shadowguard-backend-service \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --resource-id service/shadowguard-cluster/shadowguard-backend-service \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-name cpu-scaling-policy \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration '{
    "TargetValue": 70.0,
    "PredefinedMetricSpecification": {
      "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
    },
    "ScaleInCooldown": 300,
    "ScaleOutCooldown": 60
  }'
```

---

## Step 8: Monitoring & Logging

### CloudWatch Alarms

```bash
# High CPU alarm
aws cloudwatch put-metric-alarm \
  --alarm-name shadowguard-high-cpu \
  --alarm-description "Alert when CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2

# Error rate alarm
aws cloudwatch put-metric-alarm \
  --alarm-name shadowguard-high-errors \
  --alarm-description "Alert on high error rate" \
  --metric-name 5XXError \
  --namespace AWS/ApplicationELB \
  --statistic Sum \
  --period 60 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

### Enable CloudWatch Logs

Already configured in task definition.

---

## Step 9: Security Hardening

### Security Groups

**Backend Security Group:**
```bash
# Allow HTTPS from ALB only
aws ec2 authorize-security-group-ingress \
  --group-id sg-backend \
  --protocol tcp \
  --port 8000 \
  --source-group sg-alb
```

**Database Security Group:**
```bash
# Allow PostgreSQL from backend only
aws ec2 authorize-security-group-ingress \
  --group-id sg-database \
  --protocol tcp \
  --port 5432 \
  --source-group sg-backend
```

### WAF (Web Application Firewall)

```bash
# Create WAF WebACL
aws wafv2 create-web-acl \
  --name shadowguard-waf \
  --scope REGIONAL \
  --default-action Allow={} \
  --rules file://waf-rules.json

# Associate with ALB
aws wafv2 associate-web-acl \
  --web-acl-arn arn:aws:wafv2:us-east-1:123456789:regional/webacl/shadowguard-waf/xxxxx \
  --resource-arn arn:aws:elasticloadbalancing:us-east-1:123456789:loadbalancer/app/shadowguard-alb/xxxxx
```

---

## Step 10: Backup & Disaster Recovery

### RDS Automated Backups

```bash
aws rds modify-db-instance \
  --db-instance-identifier shadowguard-db \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00"
```

### S3 Versioning

```bash
aws s3api put-bucket-versioning \
  --bucket shadowguard-frontend \
  --versioning-configuration Status=Enabled
```

---

## Cost Estimation

### Monthly Costs (Approximate)

| Service | Configuration | Cost |
|---------|--------------|------|
| ECS Fargate | 2 tasks (0.5 vCPU, 1GB) | $30 |
| RDS PostgreSQL | db.t3.micro | $15 |
| ALB | Standard | $20 |
| CloudFront | 1TB transfer | $85 |
| S3 | 10GB storage | $0.23 |
| Route 53 | 1 hosted zone | $0.50 |
| **Total** | | **~$150/month** |

*Costs scale with usage. Add 20-30% for data transfer and CloudWatch.*

---

## Deployment Checklist

- [ ] Database created and initialized
- [ ] Backend Docker image built and pushed
- [ ] ECS cluster and service running
- [ ] Load balancer configured
- [ ] Frontend built and uploaded to S3
- [ ] CloudFront distribution created
- [ ] DNS records configured
- [ ] SSL certificates validated
- [ ] Auto scaling configured
- [ ] Monitoring and alarms set up
- [ ] Security groups configured
- [ ] WAF rules applied
- [ ] Backups enabled
- [ ] Test end-to-end functionality

---

## Post-Deployment

1. **Test System:**
   - Access frontend: https://app.shadowguard.com
   - Verify API: https://api.shadowguard.com/health
   - Deploy test agent
   - Verify data flow

2. **Monitor:**
   - Check CloudWatch metrics
   - Review application logs
   - Monitor costs

3. **Document:**
   - Record all ARNs and IDs
   - Document configuration
   - Create runbook

---

## Troubleshooting

### Backend Not Responding

```bash
# Check ECS tasks
aws ecs list-tasks --cluster shadowguard-cluster

# View logs
aws logs tail /ecs/shadowguard-backend --follow
```

### Frontend Not Loading

```bash
# Check CloudFront distribution
aws cloudfront get-distribution --id E123456

# Invalidate cache
aws cloudfront create-invalidation --distribution-id E123456 --paths "/*"
```

### Database Connection Issues

```bash
# Test connection from ECS task
aws ecs execute-command \
  --cluster shadowguard-cluster \
  --task task-id \
  --container shadowguard-backend \
  --interactive \
  --command "/bin/bash"

# Inside container
psql -h shadowguard-db.xxxxx.rds.amazonaws.com -U shadowguard
```

---

## Maintenance

### Update Backend

```bash
# Build new image
docker build -t shadowguard-backend:v2 .
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/shadowguard-backend:v2

# Update service
aws ecs update-service \
  --cluster shadowguard-cluster \
  --service shadowguard-backend-service \
  --force-new-deployment
```

### Update Frontend

```bash
# Build
npm run build

# Deploy
aws s3 sync dist/ s3://shadowguard-frontend --delete

# Invalidate CloudFront
aws cloudfront create-invalidation --distribution-id E123456 --paths "/*"
```

---

## Next Steps

1. Setup CI/CD pipeline (GitHub Actions)
2. Configure monitoring dashboards
3. Implement backup testing
4. Create disaster recovery plan
5. Setup staging environment
