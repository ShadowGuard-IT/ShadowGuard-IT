# ShadowGuard User Guide

## Overview

ShadowGuard provides real-time visibility and control over cloud applications used in your organization.

---

## Dashboard Overview

### Main Navigation

**Dashboard** - Overview metrics and alerts  
**Services** - Manage discovered cloud services  
**Policies** - Configure automated rules  
**Analytics** - Reports and insights  
**Agents** - Monitor deployed endpoints  
**Audit Log** - Complete activity trail  
**Settings** - System configuration  

---

## Managing Services

### Service Discovery

Services are automatically detected when employees access them:

1. Agent monitors DNS queries and network connections
2. Backend calculates risk score (1-10)
3. Service appears in dashboard
4. Policy engine evaluates and takes action

### Service Details

Each service shows:
- **Domain**: Service URL
- **Category**: Type (file-sharing, communication, etc.)
- **Risk Score**: 1-10 (Low, Medium, High)
- **Status**: Pending, Approved, Blocked
- **First Seen**: Discovery date
- **Last Seen**: Most recent access

### Service Actions

**Approve Service:**
1. Select service from list
2. Click "Approve" button
3. Service added to whitelist
4. Employees can use freely

**Block Service:**
1. Select service from list
2. Click "Block" button
3. Service added to blocklist
4. Agent prevents access

**Bulk Actions:**
- Select multiple services
- Apply approve/block to all
- Export to CSV

---

## Policy Management

### Policy Types

**Auto-Approve Policies:**
- Automatically approve low-risk services
- Example: Productivity tools with risk ≤ 4

**Auto-Block Policies:**
- Automatically block high-risk services
- Example: File-sharing with risk ≥ 7

**Alert Policies:**
- Flag for manual review
- Example: Social media usage

### Creating Policies

1. Navigate to Policies tab
2. Click "Create Policy"
3. Configure:
   - **Name**: Descriptive policy name
   - **Conditions**: Category, risk score, domain
   - **Action**: Approve, Block, or Alert
   - **Notify**: Email/Slack notifications
4. Save and enable

### Example Policies

**Block High-Risk File Sharing:**
```
Conditions:
  - Category = "file-sharing"
  - Risk Score >= 7
Action: Block
Notify: Yes
```

**Auto-Approve Productivity:**
```
Conditions:
  - Category = "productivity"
  - Risk Score <= 4
Action: Approve
Notify: No
```

---

## Analytics & Reporting

### Dashboard Metrics

**Total Services**: All discovered services  
**High Risk**: Services with risk score ≥ 7  
**Blocked**: Services blocked by policies  
**Approved**: Services approved for use  
**Pending**: Services awaiting review  

### Risk Distribution

View services by risk level:
- **High (7-10)**: Immediate attention required
- **Medium (4-6)**: Review recommended
- **Low (1-3)**: Generally safe

### Category Breakdown

See which types of services are most used:
- File Sharing
- Communication
- Social Media
- Developer Tools
- Productivity

### Timeline Analysis

Track service discoveries over time:
- 7-day trend
- 30-day trend
- Custom date ranges

### Export Reports

1. Select date range
2. Choose report type
3. Click "Export"
4. Download CSV or PDF

---

## Agent Management

### Agent Status

**Online** (🟢): Active and sending data  
**Warning** (🟡): No data in 5-60 minutes  
**Offline** (🔴): No data for 60+ minutes  

### Agent Details

View per-agent information:
- Hostname and username
- Last seen timestamp
- Services discovered
- Event count
- Recent activity

### Agent Actions

**View Details**: Click agent to see full information  
**Filter**: Search by hostname or status  
**Export**: Download agent inventory  

---

## Audit Log

### Tracked Events

- Service discovered
- Service approved/blocked
- Policy triggered
- Agent registered/offline
- Configuration changes

### Filtering Logs

Filter by:
- **Action Type**: Discovery, approval, block, etc.
- **User**: Who performed action
- **Date Range**: Specific time period
- **Service**: Specific domain

### Export Audit Trail

1. Apply filters
2. Click "Export"
3. Download CSV for compliance

---

## Settings

### Risk Scoring

Adjust risk calculation weights:
- **Threat Intelligence**: 40% (default)
- **Category Risk**: 30% (default)
- **Usage Patterns**: 30% (default)

Total must equal 100%.

### Notifications

Configure alerts:
- **Email Alerts**: Enable/disable
- **High-Risk Discovery**: Alert on risk ≥ 7
- **Policy Triggers**: Alert on auto-block
- **Agent Offline**: Alert when agent stops
- **Recipients**: Email addresses

### Integrations

Connect external services:
- **Slack**: Webhook URL for notifications
- **Microsoft Teams**: Webhook URL
- **SIEM**: Forward logs to security system
- **VirusTotal**: Threat intelligence API

---

## Best Practices

### Service Management

1. **Review high-risk services daily**
2. **Approve necessary services promptly**
3. **Document approval reasons**
4. **Regularly audit approved list**

### Policy Configuration

1. **Start with conservative policies**
2. **Monitor policy effectiveness**
3. **Adjust based on false positives**
4. **Document policy rationale**

### Agent Deployment

1. **Deploy to all endpoints**
2. **Monitor agent health**
3. **Investigate offline agents**
4. **Keep agents updated**

### Compliance

1. **Export audit logs monthly**
2. **Review access patterns**
3. **Document policy changes**
4. **Maintain approval records**

---

## Common Workflows

### Workflow 1: New Service Discovered

1. Service appears in dashboard (Pending)
2. Review risk score and category
3. Check if legitimate business need
4. Approve or block
5. Document decision in notes

### Workflow 2: High-Risk Alert

1. Receive email alert
2. Open dashboard
3. Review service details
4. Check which employees using
5. Block if unauthorized
6. Communicate with team

### Workflow 3: Policy Creation

1. Identify pattern (e.g., many file-sharing services)
2. Create policy to auto-block high-risk
3. Enable and monitor
4. Adjust if needed
5. Document policy purpose

---

## Keyboard Shortcuts

- `Ctrl+K`: Search services
- `Ctrl+F`: Filter current view
- `Ctrl+E`: Export current view
- `Ctrl+R`: Refresh data
- `Esc`: Close modal/dialog

---

## Support

For assistance:
- Check [Troubleshooting](./TROUBLESHOOTING.md)
- Review [API Documentation](./API.md)
- Contact: support@shadowguard.io
