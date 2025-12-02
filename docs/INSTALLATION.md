# ShadowGuard Installation Guide

## System Requirements

### Backend Server
- **OS**: Linux (Ubuntu 20.04+) or Windows Server 2019+
- **CPU**: 2+ cores
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 20GB minimum
- **Python**: 3.11 or higher

### Agent (Endpoint)
- **OS**: Windows 10/11, macOS 10.15+, Linux
- **RAM**: 512MB
- **Storage**: 100MB
- **Python**: 3.11 or higher
- **Privileges**: Administrator/root for DNS monitoring

### Dashboard Access
- **Browser**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+

---

## Installation Steps

### 1. Database Setup (Supabase)

**Create Supabase Project:**
1. Go to https://supabase.com
2. Create new project
3. Note your project URL and service key

**Initialize Database:**
1. Open Supabase SQL Editor
2. Copy contents of `SUPABASE_SETUP.sql`
3. Execute the SQL script
4. Verify tables created: `services`, `telemetry_events`

---

### 2. Backend Installation

**Install Dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

**Configure Environment:**
```bash
# Create .env file
cat > .env << EOF
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your_service_role_key
AGENT_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
EOF
```

**Start Backend:**
```bash
# Development
python -m uvicorn main_quick:app --reload --port 8000

# Production
python -m uvicorn main_quick:app --host 0.0.0.0 --port 8000 --workers 4
```

**Verify:**
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

---

### 3. Dashboard Installation

**Install Dependencies:**
```bash
cd shadowguard-main/shadowguard-main
npm install
```

**Configure Environment:**
```bash
# Create .env file
echo "VITE_API_URL=http://localhost:8000/api" > .env
```

**Start Dashboard:**
```bash
# Development
npm run dev

# Production build
npm run build
```

**Access:** http://localhost:5173

---

### 4. Agent Deployment

**Install Dependencies:**
```bash
cd agent
pip install -r requirements.txt
```

**Configure Agent:**
```bash
# Edit agent/.env
SHADOWGUARD_API=http://your-backend-server:8000
AGENT_TOKEN=your_agent_token_from_backend
USE_TLS=false
```

**Deploy Agent:**

**Windows:**
```bash
# Run as Administrator
python agent.py
```

**Linux/macOS:**
```bash
sudo python agent.py
```

**Verify:**
- Agent console shows "✓ Detected: domain.com"
- Dashboard shows agent in Agents tab
- Services appear in Services tab

---

## Post-Installation

### 1. Test System
```bash
# Test telemetry
curl -X POST http://localhost:8000/api/telemetry \
  -H "Authorization: Bearer your_agent_token" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"test","hostname":"test","username":"test","domain":"test.com","process_name":"test","event_type":"dns_query"}'

# Check services
curl http://localhost:8000/api/services
```

### 2. Create First Admin User
```bash
# Access dashboard
# Navigate to Settings > Users
# Create admin account
```

### 3. Configure Policies
```bash
# Dashboard > Policies
# Create default policies:
# - Block high-risk file sharing (risk >= 7)
# - Auto-approve productivity tools (risk <= 4)
```

---

## Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Find process
netstat -ano | findstr :8000
# Kill process or use different port
```

**Database connection failed:**
- Verify Supabase URL and key in .env
- Check Supabase project is active
- Test connection in Supabase dashboard

### Agent Issues

**Permission denied:**
- Run as Administrator (Windows) or sudo (Linux/macOS)
- Required for DNS packet capture

**Connection refused:**
- Verify backend is running
- Check firewall allows port 8000
- Verify AGENT_TOKEN matches backend

### Dashboard Issues

**API connection failed:**
- Verify VITE_API_URL in .env
- Check backend is accessible
- Verify CORS settings in backend

---

## Next Steps

1. Deploy agents to endpoints: [AGENT_DEPLOYMENT.md](./AGENT_DEPLOYMENT.md)
2. Configure policies: [USER_GUIDE.md](./USER_GUIDE.md)
3. Setup AWS deployment: [DEPLOYMENT.md](./DEPLOYMENT.md)

---

## Security Checklist

- [ ] Change default AGENT_TOKEN
- [ ] Enable HTTPS in production
- [ ] Configure firewall rules
- [ ] Set up monitoring/alerting
- [ ] Enable audit logging
- [ ] Configure backup schedule
