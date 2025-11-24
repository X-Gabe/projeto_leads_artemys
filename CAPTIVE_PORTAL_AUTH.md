# Sistema de Autenticação Portal Cativo com WhatsApp OTP

## Visão Geral

Sistema completo de autenticação para portal cativo (captive portal) de WiFi público gratuito com integração de OTP via WhatsApp. Usuários precisam se autenticar via código OTP enviado por WhatsApp para obter acesso à internet.

### Fluxo Principal

```
1. Usuário conecta ao WiFi aberto
   ↓
2. MikroTik redireciona para portal de autenticação
   ↓
3. Usuário digita número de telefone
   ↓
4. Sistema envia OTP via WhatsApp
   ↓
5. Usuário recebe mensagem WhatsApp com código
   ↓
6. Usuário digita OTP no portal
   ↓
7. Sistema valida OTP
   ↓
8. ✅ Acesso liberado - WiFi completamente funcional
```

## Arquitetura do Sistema

### Componentes

1. **MikroTik RouterOS (Hotspot)**
   - Configura WiFi aberto
   - Redireciona tráfego não autenticado
   - Integra com servidor de autenticação via Radius/API

2. **Backend Flask (API de Autenticação)**
   - Gerencia fluxo de OTP
   - Comunica com Twilio/WhatsApp
   - Valida tokens
   - Libera acesso no MikroTik

3. **Frontend (Portal Cativo)**
   - Interface responsiva
   - Entrada de número de telefone
   - Entrada de código OTP
   - Feedback em tempo real

4. **Banco de Dados**
   - Rastreia usuários autenticados
   - Histórico de tentativas
   - Status de sessão

5. **Serviço de SMS/WhatsApp**
   - Twilio (recomendado)
   - Meta WhatsApp Business API
   - Twilio Messaging Services

---

## Modelos de Banco de Dados

### 1. Usuário de WhatsApp (`WhatsAppUser`)

```python
class WhatsAppUser(db.Model):
    __tablename__ = 'whatsapp_users'
    
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(20), unique=True, nullable=False)  # +55 11 99999-9999
    is_authenticated = db.Column(db.Boolean, default=False)
    authentication_status = db.Column(
        db.Enum('PENDING', 'OTP_SENT', 'AUTHENTICATED', 'BLOCKED'),
        default='PENDING'
    )
    otp_code = db.Column(db.String(10))
    otp_expires_at = db.Column(db.DateTime)
    otp_attempts = db.Column(db.Integer, default=0)
    max_attempts = db.Column(db.Integer, default=3)
    mac_address = db.Column(db.String(17))  # Endereço MAC do dispositivo
    session_token = db.Column(db.String(255))  # Token JWT
    ip_address = db.Column(db.String(15))
    last_auth_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    authenticated_at = db.Column(db.DateTime)
    expires_at = db.Column(db.DateTime)  # Expiração da sessão de WiFi
    
    def is_valid_otp(self, otp):
        """Valida se o OTP é correto e não expirou"""
        if self.otp_code != otp:
            return False
        if datetime.utcnow() > self.otp_expires_at:
            return False
        return True
```

### 2. Sessão de WiFi (`WiFiSession`)

```python
class WiFiSession(db.Model):
    __tablename__ = 'wifi_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('whatsapp_users.id'))
    mac_address = db.Column(db.String(17))  # Identifica dispositivo
    ip_address = db.Column(db.String(15))
    session_token = db.Column(db.String(255), unique=True)
    bandwidth_limit_mbps = db.Column(db.Integer, default=10)  # Limite de banda
    session_start = db.Column(db.DateTime, default=datetime.utcnow)
    session_expires = db.Column(db.DateTime)  # Expira em 24h
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    data_uploaded_mb = db.Column(db.Float, default=0)
    data_downloaded_mb = db.Column(db.Float, default=0)
    status = db.Column(
        db.Enum('ACTIVE', 'INACTIVE', 'EXPIRED', 'BLOCKED'),
        default='ACTIVE'
    )
    
    def is_expired(self):
        return datetime.utcnow() > self.session_expires
```

### 3. Log de Tentativas (`AuthenticationLog`)

```python
class AuthenticationLog(db.Model):
    __tablename__ = 'auth_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(20))
    action = db.Column(db.String(50))  # 'OTP_REQUEST', 'OTP_VERIFY', 'SUCCESS', 'FAILED'
    ip_address = db.Column(db.String(15))
    mac_address = db.Column(db.String(17))
    reason = db.Column(db.String(255))  # Motivo se falhou
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## Endpoints da API

### 1. Solicitar OTP

**POST** `/api/v1/hotspot/request-otp`

```json
Request:
{
  "phone_number": "+55 11 99999-9999",
  "mac_address": "aa:bb:cc:dd:ee:ff",
  "ip_address": "192.168.1.100"
}

Response (200):
{
  "status": "OTP_SENT",
  "message": "OTP enviado para +55 11 99999-9999",
  "expires_in": 600,
  "attempts_remaining": 3
}

Response (429):
{
  "error": "Too many requests",
  "retry_after": 60
}
```

### 2. Verificar OTP

**POST** `/api/v1/hotspot/verify-otp`

```json
Request:
{
  "phone_number": "+55 11 99999-9999",
  "otp_code": "123456",
  "mac_address": "aa:bb:cc:dd:ee:ff"
}

Response (200):
{
  "status": "AUTHENTICATED",
  "session_token": "eyJhbGciOiJIUzI1NiIs...",
  "expires_in": 86400,
  "message": "Autenticação bem-sucedida!"
}

Response (401):
{
  "error": "Invalid OTP",
  "attempts_remaining": 2
}

Response (429):
{
  "error": "Too many failed attempts. Try again later."
}
```

### 3. Verificar Status de Sessão

**GET** `/api/v1/hotspot/session-status`

```json
Headers:
{
  "Authorization": "Bearer <session_token>"
}

Response (200):
{
  "authenticated": true,
  "expires_at": "2025-11-25T03:00:00Z",
  "time_remaining": "23:45:30",
  "bandwidth_limit_mbps": 10,
  "data_usage": {
    "uploaded_mb": 45.2,
    "downloaded_mb": 234.8
  }
}
```

### 4. Logout (Encerrar Sessão)

**POST** `/api/v1/hotspot/logout`

```json
Headers:
{
  "Authorization": "Bearer <session_token>"
}

Response (200):
{
  "status": "logged_out",
  "message": "Sessão encerrada com sucesso"
}
```

---

## Configuração MikroTik

### Habilitar Hotspot

```bash
# Criar Interface de Hotspot
/ip hotspot
add name=hotspot1 interface=ether2 address-pool=hotspot-pool profile=hotspot

# Criar Pool de IPs
/ip pool
add name=hotspot-pool ranges=192.168.89.2-192.168.89.254

# Configurar perfil de Hotspot
/ip hotspot profile
add name=hotspot login-by=http http-proxy=192.168.88.1:8080
```

### URL de Redirect para Portal

```bash
/ip hotspot walled-garden
add comment="Redirect Portal" dst-address=seu-dominio.com disabled=no

# Configurar redirect automático
/ip hotspot user profile
add name=default redirect-url=http://seu-dominio.com/portal
```

---

## Implementação do Backend

Ver arquivo `app/api/v1/hotspot.py` para detalhes completos de implementação.
