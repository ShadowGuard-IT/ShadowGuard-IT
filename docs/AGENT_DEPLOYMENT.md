# Agent Deployment Guide

## Overview

The ShadowGuard agent is a lightweight monitoring service that runs on employee endpoints to detect Shadow IT usage.

---

## Deployment Methods

### Method 1: Manual Installation (Testing)
### Method 2: Group Policy (Windows Domain)
### Method 3: MDM (Mobile Device Management)
### Method 4: Configuration Management (Ansible/Puppet)

---

## Method 1: Manual Installation

### Windows

**1. Download Agent:**
```powershell
# Download from your distribution server
Invoke-WebRequest -Uri "https://your-server.com/agent/shadowguard-agent.zip" -OutFile "shadowguard-agent.zip"
Expand-Archive shadowguard-agent.zip -DestinationPath "C:\Program Files\ShadowGuard"
```

**2. Configure:**
```powershell
# Edit C:\Program Files\ShadowGuard\agent\.env
SHADOWGUARD_API=https://your-backend.com
AGENT_TOKEN=your_secure_token
USE_TLS=true
```

**3. Install as Service:**
```powershell
# Run as Administrator
cd "C:\Program Files\ShadowGuard\agent"
python install_service.py
```

**4. Start Service:**
```powershell
Start-Service ShadowGuardAgent
```

### macOS

**1. Download Agent:**
```bash
curl -O https://your-server.com/agent/shadowguard-agent.tar.gz
tar -xzf shadowguard-agent.tar.gz
sudo mv shadowguard-agent /usr/local/shadowguard
```

**2. Configure:**
```bash
sudo nano /usr/local/shadowguard/agent/.env
# Add configuration
```

**3. Install Launch Daemon:**
```bash
sudo cp /usr/local/shadowguard/com.shadowguard.agent.plist /Library/LaunchDaemons/
sudo launchctl load /Library/LaunchDaemons/com.shadowguard.agent.plist
```

### Linux

**1. Download Agent:**
```bash
wget https://your-server.com/agent/shadowguard-agent.tar.gz
tar -xzf shadowguard-agent.tar.gz
sudo mv shadowguard-agent /opt/shadowguard
```

**2. Configure:**
```bash
sudo nano /opt/shadowguard/agent/.env
```

**3. Install Systemd Service:**
```bash
sudo cp /opt/shadowguard/shadowguard.service /etc/systemd/system/
sudo systemctl enable shadowguard
sudo systemctl start shadowguard
```

---

## Method 2: Group Policy Deployment (Windows)

### Prerequisites
- Windows Active Directory domain
- Administrative access to Group Policy
- Network share for agent files

### Steps

**1. Prepare Agent Package:**
```powershell
# Create MSI installer (recommended)
# Or use PowerShell script deployment
```

**2. Create GPO:**
```
1. Open Group Policy Management
2. Create new GPO: "ShadowGuard Agent Deployment"
3. Link to target OU (e.g., "Workstations")
```

**3. Configure Software Installation:**
```
Computer Configuration > Policies > Software Settings > Software Installation
- Add new package
- Point to agent MSI on network share
- Set to "Assigned"
```

**4. Deploy Configuration:**
```
Computer Configuration > Preferences > Windows Settings > Files
- Copy agent/.env to C:\Program Files\ShadowGuard\agent\.env
- Set permissions: SYSTEM and Administrators only
```

**5. Force Update:**
```powershell
gpupdate /force
```

---

## Method 3: MDM Deployment

### Intune (Microsoft)

**1. Package Agent:**
- Create .intunewin package
- Include agent files and configuration

**2. Upload to Intune:**
```
Apps > Windows > Add > Line-of-business app
- Upload .intunewin file
- Configure install command: install.ps1
- Configure uninstall command: uninstall.ps1
```

**3. Assign to Groups:**
- Select target device groups
- Set as "Required"
- Deploy

### Jamf (macOS)

**1. Create Package:**
```bash
# Create .pkg installer
pkgbuild --root /path/to/agent --identifier com.shadowguard.agent --version 1.0 shadowguard-agent.pkg
```

**2. Upload to Jamf:**
```
Settings > Computer Management > Packages
- Upload shadowguard-agent.pkg
```

**3. Create Policy:**
```
Computers > Policies > New
- Add package: shadowguard-agent.pkg
- Trigger: Enrollment Complete
- Scope: All Computers
```

---

## Method 4: Configuration Management

### Ansible

**Create Playbook:**
```yaml
# shadowguard-agent.yml
---
- name: Deploy ShadowGuard Agent
  hosts: all
  become: yes
  
  vars:
    agent_version: "1.0.0"
    backend_url: "https://your-backend.com"
    agent_token: "{{ vault_agent_token }}"
  
  tasks:
    - name: Download agent
      get_url:
        url: "https://your-server.com/agent/shadowguard-agent-{{ agent_version }}.tar.gz"
        dest: /tmp/shadowguard-agent.tar.gz
    
    - name: Extract agent
      unarchive:
        src: /tmp/shadowguard-agent.tar.gz
        dest: /opt/
        remote_src: yes
    
    - name: Configure agent
      template:
        src: agent.env.j2
        dest: /opt/shadowguard/agent/.env
        mode: '0600'
    
    - name: Install systemd service
      copy:
        src: shadowguard.service
        dest: /etc/systemd/system/shadowguard.service
    
    - name: Start agent
      systemd:
        name: shadowguard
        state: started
        enabled: yes
```

**Deploy:**
```bash
ansible-playbook -i inventory shadowguard-agent.yml
```

### Puppet

**Create Module:**
```puppet
# modules/shadowguard/manifests/init.pp
class shadowguard (
  String $backend_url,
  String $agent_token,
) {
  
  file { '/opt/shadowguard':
    ensure => directory,
  }
  
  archive { '/tmp/shadowguard-agent.tar.gz':
    ensure       => present,
    source       => 'https://your-server.com/agent/shadowguard-agent.tar.gz',
    extract      => true,
    extract_path => '/opt',
    creates      => '/opt/shadowguard/agent',
  }
  
  file { '/opt/shadowguard/agent/.env':
    ensure  => file,
    content => template('shadowguard/agent.env.erb'),
    mode    => '0600',
  }
  
  service { 'shadowguard':
    ensure => running,
    enable => true,
  }
}
```

---

## Agent Configuration

### Required Settings

```env
# Backend connection
SHADOWGUARD_API=https://your-backend.com
AGENT_TOKEN=your_secure_token

# Security
USE_TLS=true

# Optional: Employee info
EMPLOYEE_NAME=Auto-detected
EMPLOYEE_EMAIL=Auto-detected
DEPARTMENT=Auto-detected
```

### Advanced Settings

```env
# Monitoring intervals
CHECK_INTERVAL=10

# Feature toggles
ENABLE_DNS_MONITORING=true
ENABLE_PROCESS_MONITORING=true
ENABLE_BROWSER_MONITORING=true

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/shadowguard/agent.log
```

---

## Verification

### Check Agent Status

**Windows:**
```powershell
Get-Service ShadowGuardAgent
# Should show "Running"
```

**macOS:**
```bash
sudo launchctl list | grep shadowguard
# Should show process ID
```

**Linux:**
```bash
systemctl status shadowguard
# Should show "active (running)"
```

### Test Connectivity

```bash
# Check agent logs
tail -f /var/log/shadowguard/agent.log

# Should see:
# "✓ Detected: domain.com (process.exe)"
```

### Verify in Dashboard

1. Open ShadowGuard dashboard
2. Navigate to Agents tab
3. Find agent by hostname
4. Status should be "Online" (🟢)

---

## Troubleshooting

### Agent Not Starting

**Check logs:**
```bash
# Windows
type "C:\Program Files\ShadowGuard\agent\agent.log"

# Linux/macOS
tail -f /var/log/shadowguard/agent.log
```

**Common issues:**
- Missing Python dependencies: `pip install -r requirements.txt`
- Permission denied: Run as Administrator/root
- Port blocked: Check firewall rules

### Agent Not Sending Data

**Test backend connection:**
```bash
curl -X POST https://your-backend.com/api/telemetry \
  -H "Authorization: Bearer your_agent_token" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"test","hostname":"test","username":"test","domain":"test.com","process_name":"test","event_type":"dns_query"}'
```

**Check:**
- AGENT_TOKEN matches backend
- Backend URL is correct
- Firewall allows outbound HTTPS
- DNS resolution works

### High CPU/Memory Usage

**Adjust monitoring intervals:**
```env
CHECK_INTERVAL=30  # Increase from 10 to 30 seconds
```

**Disable features:**
```env
ENABLE_BROWSER_MONITORING=false  # If not needed
```

---

## Uninstallation

### Windows
```powershell
Stop-Service ShadowGuardAgent
sc.exe delete ShadowGuardAgent
Remove-Item -Recurse "C:\Program Files\ShadowGuard"
```

### macOS
```bash
sudo launchctl unload /Library/LaunchDaemons/com.shadowguard.agent.plist
sudo rm /Library/LaunchDaemons/com.shadowguard.agent.plist
sudo rm -rf /usr/local/shadowguard
```

### Linux
```bash
sudo systemctl stop shadowguard
sudo systemctl disable shadowguard
sudo rm /etc/systemd/system/shadowguard.service
sudo rm -rf /opt/shadowguard
```

---

## Security Considerations

### Agent Security

- Agent runs with elevated privileges (required for DNS monitoring)
- Configuration file contains sensitive token
- Ensure proper file permissions (600)
- Use TLS for backend communication

### Network Security

- Agent only sends metadata (no content)
- All communication encrypted (HTTPS)
- No inbound connections required
- Firewall: Allow outbound HTTPS to backend

### Privacy

- No keystroke logging
- No screenshot capture
- No file content inspection
- Only domain names and process names collected

---

## Scaling Deployment

### 100-500 Endpoints
- Manual or GPO deployment
- Single backend server
- Supabase free tier

### 500-5000 Endpoints
- GPO or MDM deployment
- Load-balanced backend (2+ servers)
- Supabase Pro tier

### 5000+ Endpoints
- Configuration management (Ansible/Puppet)
- Auto-scaling backend (AWS ECS)
- Dedicated PostgreSQL (RDS)

---

## Next Steps

1. Test deployment on pilot group
2. Monitor agent health
3. Adjust policies based on discoveries
4. Roll out to organization
5. Setup monitoring and alerts
