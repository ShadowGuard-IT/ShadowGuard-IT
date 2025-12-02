# ShadowGuard API Documentation

Base URL: `https://api.shadowguard.com` (or `http://localhost:8000` for development)

---

## Authentication

All API requests require authentication using Bearer tokens.

```bash
Authorization: Bearer YOUR_AGENT_TOKEN
```

---

## Endpoints

### Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy"
}
```

---

### Telemetry

**POST** `/api/telemetry`

Submit telemetry data from agent.

**Headers:**
```
Authorization: Bearer YOUR_AGENT_TOKEN
Content-Type: application/json
```

**Request Body:**
```json
{
  "agent_id": "agent-001",
  "hostname": "DESKTOP-ABC123",
  "username": "john.doe",
  "domain": "dropbox.com",
  "process_name": "chrome.exe",
  "event_type": "dns_query"
}
```

**Response:**
```json
{
  "status": "ok",
  "message": "Telemetry received"
}
```

---

### Services

**GET** `/api/services`

Get all discovered services.

**Response:**
```json
{
  "services": [
    {
      "id": "uuid",
      "domain": "dropbox.com",
      "service_name": "Dropbox",
      "category": "file-sharing",
      "risk_score": 8,
      "status": "blocked",
      "first_seen": "2024-01-01T10:00:00Z",
      "last_seen": "2024-01-15T14:30:00Z"
    }
  ],
  "count": 1
}
```

**GET** `/api/services/{service_id}`

Get specific service details.

**Response:**
```json
{
  "id": "uuid",
  "domain": "dropbox.com",
  "service_name": "Dropbox",
  "category": "file-sharing",
  "risk_score": 8,
  "status": "blocked",
  "first_seen": "2024-01-01T10:00:00Z",
  "last_seen": "2024-01-15T14:30:00Z"
}
```

**POST** `/api/services/{service_id}/status`

Update service status.

**Request Body:**
```json
{
  "status": "approved"
}
```

**Response:**
```json
{
  "status": "ok",
  "message": "Service status updated to approved"
}
```

---

### Analytics

**GET** `/api/analytics/summary`

Get analytics summary.

**Response:**
```json
{
  "total_services": 150,
  "high_risk": 25,
  "blocked": 30,
  "approved": 100,
  "pending": 20,
  "total_events": 5000
}
```

---

## Error Responses

**400 Bad Request:**
```json
{
  "detail": "Invalid domain format"
}
```

**401 Unauthorized:**
```json
{
  "detail": "Invalid agent token"
}
```

**404 Not Found:**
```json
{
  "detail": "Service not found"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Database connection failed"
}
```

---

## Rate Limiting

- 100 requests per minute per IP
- 429 status code when exceeded

---

## Interactive Documentation

Visit `/docs` for Swagger UI interactive documentation.
