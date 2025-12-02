# ShadowGuard

**Enterprise Shadow IT Detection & Control Platform**

ShadowGuard helps organizations discover, assess, and manage unauthorized cloud applications used by employees, preventing security risks before they become breaches.

---

## 🎯 What is Shadow IT?

Shadow IT refers to cloud applications and services used by employees without IT department approval. This creates security risks including:
- Data breaches and leaks
- Compliance violations
- Unauthorized data storage
- Unvetted third-party access

**ShadowGuard solves this by providing real-time visibility and automated control.**

---

## 🏗️ Architecture

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│   Agent     │────────▶│   Backend   │────────▶│  Supabase   │
│  (Endpoint) │  HTTPS  │   (FastAPI) │   API   │  (Database) │
└─────────────┘         └─────────────┘         └─────────────┘
                               │
                               ▼
                        ┌─────────────┐
                        │  Dashboard  │
                        │   (React)   │
                        └─────────────┘
```

### Components

**1. Agent (Python)**
- Lightweight endpoint monitoring
- DNS query detection
- Process monitoring
- Browser history scanning
- Sends telemetry to backend

**2. Backend (FastAPI)**
- REST API for agents and dashboard
- Risk scoring engine
- Policy enforcement
- Supabase integration
- Authentication & authorization

**3. Dashboard (React)**
- Service management interface
- Analytics and reporting
- Policy configuration
- Agent monitoring
- Audit logs

**4. Database (Supabase/PostgreSQL)**
- Service inventory
- Telemetry events
- Policies and rules
- Audit trail

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase account

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/shadowguard.git
cd shadowguard
```

### 2. Setup Database
Run the SQL script in your Supabase SQL Editor:
```bash
# File: SUPABASE_SETUP.sql
```

### 3. Configure Environment
```bash
# Create .env file
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your_service_key
AGENT_TOKEN=your_secure_token
```

### 4. Start Backend
```bash
pip install -r backend/requirements.txt
python -m uvicorn backend.main_quick:app --port 8000
```

### 5. Start Dashboard
```bash
cd shadowguard-main/shadowguard-main
npm install
npm run dev
```

### 6. Deploy Agent
```bash
cd agent
pip install -r requirements.txt
python agent.py
```

**Access Dashboard:** http://localhost:5173

---

## 📊 Key Features

### Real-Time Detection
- Monitors DNS queries and network connections
- Detects cloud services instantly
- No VPN bypass possible

### Automated Risk Scoring
- Multi-factor risk analysis (1-10 scale)
- Threat intelligence integration
- Category-based risk assessment

### Policy Engine
- Auto-approve low-risk services
- Auto-block high-risk services
- Custom policy rules

### Centralized Management
- Single dashboard for all endpoints
- Approve/block services instantly
- Department-level filtering

### Compliance Ready
- Complete audit trail
- Immutable logs
- Export capabilities

---

## 🚀 Production Deployment

See [DEPLOYMENT.md](./docs/DEPLOYMENT.md) for AWS deployment guide.

---

## 📖 Documentation

- [Installation Guide](./docs/INSTALLATION.md)
- [User Guide](./docs/USER_GUIDE.md)
- [API Documentation](./docs/API.md)
- [Agent Deployment](./docs/AGENT_DEPLOYMENT.md)
- [AWS Deployment](./docs/DEPLOYMENT.md)

---

## 🔒 Security

- End-to-end encryption
- Token-based authentication
- Privacy-aware (metadata only)
- GDPR compliant
- No content inspection

---

## 📈 Use Cases

- **IT Security Teams**: Discover and control Shadow IT
- **Compliance Officers**: Ensure regulatory compliance
- **CISOs**: Reduce security risk surface
- **IT Managers**: Optimize software spending

---

## 🛠️ Tech Stack

- **Frontend**: React, TypeScript, Tailwind CSS
- **Backend**: Python, FastAPI, Uvicorn
- **Database**: PostgreSQL (Supabase)
- **Agent**: Python, Scapy, psutil
- **Deployment**: AWS (ECS, Amplify, RDS)

---

## 📄 License

MIT License - See [LICENSE](./LICENSE) for details

---

## 🤝 Support

- Documentation: [docs/](./docs/)
- Issues: [GitHub Issues](https://github.com/yourusername/shadowguard/issues)
- Email: support@shadowguard.io

---

**ShadowGuard** - Secure your organization from Shadow IT risks.
