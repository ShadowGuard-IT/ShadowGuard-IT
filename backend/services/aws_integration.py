import boto3
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime
from backend.config import settings
from backend.database import get_supabase

logger = logging.getLogger(__name__)

class AWSIntegration:
    """AWS services integration for ShadowGuard"""
    
    def __init__(self):
        self.s3_client = None
        self.lambda_client = None
        self.cloudwatch_client = None
        self._init_clients()
    
    def _init_clients(self):
        """Initialize AWS clients"""
        try:
            self.s3_client = boto3.client('s3', region_name=settings.aws_region)
            self.lambda_client = boto3.client('lambda', region_name=settings.aws_region)
            self.cloudwatch_client = boto3.client('cloudwatch', region_name=settings.aws_region)
        except Exception as e:
            logger.warning(f"AWS clients initialization failed: {e}")
    
    async def store_telemetry_s3(self, telemetry_data: Dict, bucket_name: str):
        """Store telemetry data in S3 for long-term storage"""
        if not self.s3_client:
            logger.warning("S3 client not available")
            return False
        
        try:
            # Create S3 key with date partitioning
            date_prefix = datetime.utcnow().strftime("%Y/%m/%d")
            timestamp = datetime.utcnow().strftime("%H%M%S")
            key = f"telemetry/{date_prefix}/{telemetry_data.get('agent_id', 'unknown')}-{timestamp}.json"
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=json.dumps(telemetry_data),
                ContentType='application/json'
            )
            
            logger.info(f"Telemetry stored in S3: {key}")
            return True
            
        except Exception as e:
            logger.error(f"S3 storage failed: {e}")
            return False
    
    async def trigger_lambda_analysis(self, service_data: Dict, function_name: str):
        """Trigger Lambda function for advanced analysis"""
        if not self.lambda_client:
            logger.warning("Lambda client not available")
            return None
        
        try:
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                InvocationType='Event',  # Async
                Payload=json.dumps(service_data)
            )
            
            logger.info(f"Lambda function {function_name} triggered")
            return response
            
        except Exception as e:
            logger.error(f"Lambda invocation failed: {e}")
            return None
    
    async def send_cloudwatch_metrics(self, metrics: List[Dict]):
        """Send custom metrics to CloudWatch"""
        if not self.cloudwatch_client:
            logger.warning("CloudWatch client not available")
            return False
        
        try:
            metric_data = []
            for metric in metrics:
                metric_data.append({
                    'MetricName': metric['name'],
                    'Value': metric['value'],
                    'Unit': metric.get('unit', 'Count'),
                    'Dimensions': metric.get('dimensions', []),
                    'Timestamp': datetime.utcnow()
                })
            
            self.cloudwatch_client.put_metric_data(
                Namespace='ShadowGuard',
                MetricData=metric_data
            )
            
            logger.info(f"Sent {len(metrics)} metrics to CloudWatch")
            return True
            
        except Exception as e:
            logger.error(f"CloudWatch metrics failed: {e}")
            return False
    
    async def export_to_s3(self, data: Dict, bucket_name: str, key_prefix: str = "exports"):
        """Export analytics data to S3"""
        if not self.s3_client:
            return False
        
        try:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            key = f"{key_prefix}/shadowguard_export_{timestamp}.json"
            
            self.s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=json.dumps(data, indent=2),
                ContentType='application/json'
            )
            
            # Generate presigned URL for download
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': key},
                ExpiresIn=3600  # 1 hour
            )
            
            return {"success": True, "download_url": url, "key": key}
            
        except Exception as e:
            logger.error(f"S3 export failed: {e}")
            return {"success": False, "error": str(e)}

# Global AWS integration instance
aws_integration = AWSIntegration()

async def process_high_risk_service(service: Dict):
    """Process high-risk service with AWS Lambda"""
    if service.get("risk_score", 0) >= 7:
        await aws_integration.trigger_lambda_analysis(
            service, 
            "shadowguard-risk-analyzer"
        )

async def send_discovery_metrics():
    """Send discovery metrics to CloudWatch"""
    try:
        supabase = get_supabase()
        
        # Get service counts by status
        services = supabase.table("services").select("status, risk_score").execute()
        
        status_counts = {"pending": 0, "approved": 0, "blocked": 0}
        risk_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        
        for service in services.data or []:
            status = service.get("status", "pending")
            risk_score = service.get("risk_score", 0)
            
            status_counts[status] = status_counts.get(status, 0) + 1
            
            if risk_score >= 9:
                risk_counts["critical"] += 1
            elif risk_score >= 7:
                risk_counts["high"] += 1
            elif risk_score >= 4:
                risk_counts["medium"] += 1
            else:
                risk_counts["low"] += 1
        
        # Prepare metrics
        metrics = []
        for status, count in status_counts.items():
            metrics.append({
                "name": "ServicesByStatus",
                "value": count,
                "dimensions": [{"Name": "Status", "Value": status}]
            })
        
        for risk, count in risk_counts.items():
            metrics.append({
                "name": "ServicesByRisk",
                "value": count,
                "dimensions": [{"Name": "RiskLevel", "Value": risk}]
            })
        
        await aws_integration.send_cloudwatch_metrics(metrics)
        
    except Exception as e:
        logger.error(f"Metrics sending failed: {e}")

async def backup_to_s3(bucket_name: str):
    """Backup database to S3"""
    try:
        supabase = get_supabase()
        
        # Export all data
        services = supabase.table("services").select("*").execute()
        telemetry = supabase.table("telemetry_events").select("*").limit(10000).execute()
        policies = supabase.table("policies").select("*").execute()
        audit_log = supabase.table("audit_log").select("*").limit(5000).execute()
        
        backup_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "services": services.data,
            "telemetry_events": telemetry.data,
            "policies": policies.data,
            "audit_log": audit_log.data
        }
        
        result = await aws_integration.export_to_s3(
            backup_data, 
            bucket_name, 
            "backups"
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Backup failed: {e}")
        return {"success": False, "error": str(e)}