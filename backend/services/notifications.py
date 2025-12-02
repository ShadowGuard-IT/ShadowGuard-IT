import logging

logger = logging.getLogger(__name__)

async def send_discovery_alert(service: dict):
    """Send alert when new high-risk service is discovered"""
    try:
        risk_score = service.get('risk_score', 0)
        if risk_score >= 7:
            logger.warning(f"High-risk service discovered: {service.get('domain')} (Risk: {risk_score})")
            # TODO: Implement email/Slack notifications
    except Exception as e:
        logger.error(f"Failed to send discovery alert: {e}")

async def send_alert(title: str, message: str, severity: str = "medium"):
    """Send generic alert notification"""
    try:
        logger.info(f"[{severity.upper()}] {title}: {message}")
        # TODO: Implement email/Slack/SNS notifications
    except Exception as e:
        logger.error(f"Failed to send alert: {e}")
