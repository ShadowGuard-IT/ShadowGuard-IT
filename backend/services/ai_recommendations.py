from backend.database import get_supabase
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Comprehensive recommendation database with risk scores and features
RECOMMENDATIONS_DB = {
    # File Sharing & Transfer
    "file-sharing": {
        "high-risk": ["wetransfer", "sendspace", "mediafire", "mega", "rapidshare"],
        "alternatives": [
            {
                "name": "OneDrive for Business",
                "risk_score": 2,
                "cost": "Included with Microsoft 365",
                "setup_difficulty": "Easy",
                "features": ["Enterprise security", "Compliance controls", "Unlimited storage", "Version history"],
                "why_safer": "Enterprise-grade encryption, DLP policies, admin controls",
                "url": "https://www.microsoft.com/microsoft-365/onedrive/onedrive-for-business"
            },
            {
                "name": "SharePoint Online",
                "risk_score": 2,
                "cost": "Included with Microsoft 365",
                "setup_difficulty": "Medium",
                "features": ["Team collaboration", "Access controls", "Audit logs", "Integration with Office"],
                "why_safer": "Full audit trail, granular permissions, compliance certifications",
                "url": "https://www.microsoft.com/microsoft-365/sharepoint/collaboration"
            },
            {
                "name": "Google Drive Enterprise",
                "risk_score": 3,
                "cost": "Part of Google Workspace ($12-18/user/month)",
                "setup_difficulty": "Easy",
                "features": ["Advanced security", "Team drives", "Vault for eDiscovery", "DLP"],
                "why_safer": "Enterprise controls, data loss prevention, compliance tools",
                "url": "https://workspace.google.com/products/drive/"
            },
            {
                "name": "Box Enterprise",
                "risk_score": 3,
                "cost": "$20-35/user/month",
                "setup_difficulty": "Medium",
                "features": ["Advanced security", "Workflow automation", "E-signatures", "Compliance"],
                "why_safer": "Built for enterprise, strong compliance, granular controls",
                "url": "https://www.box.com/"
            }
        ]
    },
    
    # Communication & Messaging
    "communication": {
        "high-risk": ["whatsapp", "telegram", "discord", "skype"],
        "alternatives": [
            {
                "name": "Microsoft Teams",
                "risk_score": 2,
                "cost": "Included with Microsoft 365",
                "setup_difficulty": "Easy",
                "features": ["Enterprise security", "Compliance", "Integration", "Admin controls"],
                "why_safer": "Enterprise-grade security, full audit logs, data retention policies",
                "url": "https://www.microsoft.com/microsoft-teams/"
            },
            {
                "name": "Slack Enterprise Grid",
                "risk_score": 3,
                "cost": "Custom pricing",
                "setup_difficulty": "Easy",
                "features": ["Enterprise security", "DLP", "eDiscovery", "Compliance exports"],
                "why_safer": "Enterprise controls, data governance, compliance certifications",
                "url": "https://slack.com/enterprise"
            },
            {
                "name": "Zoom Enterprise",
                "risk_score": 3,
                "cost": "$19.99/user/month",
                "setup_difficulty": "Easy",
                "features": ["End-to-end encryption", "SSO", "Admin dashboard", "Recording controls"],
                "why_safer": "Enterprise security, admin controls, compliance features",
                "url": "https://zoom.us/"
            }
        ]
    },
    
    # Social Media
    "social-media": {
        "high-risk": ["facebook", "twitter", "instagram", "tiktok", "snapchat"],
        "alternatives": [
            {
                "name": "LinkedIn",
                "risk_score": 4,
                "cost": "Free (Premium $29.99/month)",
                "setup_difficulty": "Easy",
                "features": ["Professional networking", "Company pages", "Analytics", "Lead generation"],
                "why_safer": "Professional context, business-focused, less distraction",
                "url": "https://www.linkedin.com/"
            },
            {
                "name": "Yammer (Microsoft)",
                "risk_score": 2,
                "cost": "Included with Microsoft 365",
                "setup_difficulty": "Easy",
                "features": ["Enterprise social", "Private network", "Admin controls", "Integration"],
                "why_safer": "Internal only, enterprise controls, no external exposure",
                "url": "https://www.yammer.com/"
            }
        ]
    },
    
    # Project Management
    "productivity": {
        "high-risk": ["trello", "asana", "notion"],
        "alternatives": [
            {
                "name": "Microsoft Planner",
                "risk_score": 2,
                "cost": "Included with Microsoft 365",
                "setup_difficulty": "Easy",
                "features": ["Task management", "Team collaboration", "Integration", "Mobile apps"],
                "why_safer": "Enterprise security, integrated with Microsoft ecosystem",
                "url": "https://www.microsoft.com/microsoft-365/business/task-management-software"
            },
            {
                "name": "Microsoft Project",
                "risk_score": 2,
                "cost": "$10-55/user/month",
                "setup_difficulty": "Medium",
                "features": ["Advanced planning", "Resource management", "Reporting", "Enterprise controls"],
                "why_safer": "Enterprise-grade, full audit trail, compliance ready",
                "url": "https://www.microsoft.com/microsoft-365/project/"
            },
            {
                "name": "Jira (Enterprise)",
                "risk_score": 3,
                "cost": "$7.75-15.25/user/month",
                "setup_difficulty": "Medium",
                "features": ["Issue tracking", "Agile boards", "Reporting", "Enterprise security"],
                "why_safer": "Enterprise version with SSO, audit logs, admin controls",
                "url": "https://www.atlassian.com/software/jira"
            }
        ]
    },
    
    # Developer Tools
    "developer-tools": {
        "high-risk": ["github", "gitlab", "bitbucket"],
        "alternatives": [
            {
                "name": "Azure DevOps",
                "risk_score": 2,
                "cost": "Free (Premium $6/user/month)",
                "setup_difficulty": "Medium",
                "features": ["Git repos", "CI/CD", "Boards", "Enterprise security"],
                "why_safer": "Enterprise controls, integrated security, compliance features",
                "url": "https://azure.microsoft.com/services/devops/"
            },
            {
                "name": "GitHub Enterprise",
                "risk_score": 3,
                "cost": "$21/user/month",
                "setup_difficulty": "Easy",
                "features": ["Private repos", "Advanced security", "SSO", "Audit logs"],
                "why_safer": "Enterprise version with security scanning, admin controls",
                "url": "https://github.com/enterprise"
            }
        ]
    }
}

async def get_recommendations_for_service(domain: str) -> list:
    """Get AI-powered recommendations for a blocked service"""
    try:
        domain_lower = domain.lower()
        
        # Get service category from database
        supabase = get_supabase()
        service = supabase.table("services").select("category, risk_score").eq("domain", domain).execute()
        
        category = "unknown"
        risk_score = 5
        
        if service.data:
            category = service.data[0].get('category', 'unknown')
            risk_score = service.data[0].get('risk_score', 5)
        
        # Find matching category in recommendations
        for cat, data in RECOMMENDATIONS_DB.items():
            if category == cat or any(risky in domain_lower for risky in data.get('high-risk', [])):
                alternatives = data.get('alternatives', [])
                
                # Sort by risk score (lowest first)
                alternatives_sorted = sorted(alternatives, key=lambda x: x['risk_score'])
                
                # Add comparison with blocked service
                for alt in alternatives_sorted:
                    alt['risk_reduction'] = max(0, risk_score - alt['risk_score'])
                    alt['blocked_service'] = domain
                
                return alternatives_sorted
        
        # Default recommendations if no match
        return [
            {
                "name": "Contact IT Department",
                "risk_score": 0,
                "cost": "Free",
                "setup_difficulty": "Easy",
                "features": ["Personalized recommendations", "Security review", "Approved alternatives"],
                "why_safer": "IT can provide approved alternatives specific to your needs",
                "url": "mailto:it@company.com",
                "risk_reduction": risk_score,
                "blocked_service": domain
            }
        ]
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return []

async def get_recommendation_with_reasoning(domain: str, use_case: str = None) -> dict:
    """Get recommendations with detailed reasoning"""
    recommendations = await get_recommendations_for_service(domain)
    
    if not recommendations:
        return {"recommendations": [], "reasoning": "No alternatives found"}
    
    # Generate reasoning
    reasoning = f"The service '{domain}' has been blocked due to security concerns. "
    reasoning += f"We recommend the following safer alternatives that can accomplish similar tasks "
    reasoning += f"while maintaining enterprise security standards."
    
    if use_case:
        reasoning += f" Based on your use case ('{use_case}'), these alternatives are particularly suitable."
    
    return {
        "blocked_service": domain,
        "recommendations": recommendations,
        "reasoning": reasoning,
        "total_alternatives": len(recommendations)
    }

async def create_exception_request(agent_id: str, employee_name: str, department: str, 
                                   service_domain: str, reason: str) -> dict:
    """Create exception request for blocked service"""
    try:
        supabase = get_supabase()
        
        result = supabase.table("exception_requests").insert({
            "agent_id": agent_id,
            "employee_name": employee_name,
            "department": department,
            "service_domain": service_domain,
            "reason": reason,
            "status": "pending",
            "requested_at": datetime.utcnow().isoformat()
        }).execute()
        
        return {"status": "ok", "message": "Exception request submitted", "data": result.data}
    except Exception as e:
        logger.error(f"Error creating exception request: {e}")
        return {"status": "error", "message": str(e)}
