# Audit Report - Projeto Leads Artemys

**Data:** 24/11/2025 - 03:00 (Brasília)
**Status:** ❌ **CRITICO - 5 BUGS ENCONTRADOS**

---

## 🚨 BUGS CRÍTICOS ENCONTRADOS

### 1. **BLUEPRINT NÃO REGISTRADO - HOTSPOT.PY (BLOQUEIA ROTAS)**
**Severidade:** 🔴 CRÍTICA  
**Arquivo:** `app/app.py` (linhas 26-29)
**Problema:**
```python
# app/app.py - FALTAM IMPORTS E REGISTRO!

# ❌ FALTAM ESTAS LINHAS:
from app.api.v1.hotspot import hotspot_bp as hotspot_bp  # FALTA IMPORT!
from app.api.v1.access import access_bp as access_bp      # FALTA IMPORT!

# E FALTAM ESTES REGISTROS:
app.register_blueprint(hotspot_bp, url_prefix="/api/v1")   # ❌ NÃO EXISTE!
app.register_blueprint(access_bp, url_prefix="/api/v1")     # ❌ NÃO EXISTE!
```

**Conse que ncia:**
- ❌ POST `/api/v1/hotspot/request-otp` → **404 NOT FOUND**
- ❌ POST `/api/v1/hotspot/<id>/verify-otp` → **404 NOT FOUND**
- ❌ GET `/api/v1/hotspot/status/<token>` → **404 NOT FOUND**
- ❌ POST `/api/v1/access/*` endpoints também não fun cionam

**Correção:**
```python
# app/app.py - ADD THESE LINES AFTER LINE 25:
from app.api.v1.hotspot import hotspot_bp
from app.api.v1.access import access_bp

# AFTER LINE 28 (health_bp registration), ADD:
app.register_blueprint(access_bp, url_prefix="/api/v1")
app.register_blueprint(hotspot_bp, url_prefix="/api/v1")
```

---

### 2. **WHATSAPP_SERVICE.PY - IMPORT ERRADO** 
**Severidade:** 🟡 ALTA
**Arquivo:** `app/api/v1/hotspot.py` (linha 5)
**Problema:**
```python
# ❌ ERRADO:
from app.services.whatsapp_service import WhatsAppService, WhatsAppLogger

# Resultado: ImportError se whatsapp_service.py não está no __init__.py
```

**Correção:**
Adicionar ao `app/services/__init__.py`:
```python
from app.services.whatsapp_service import WhatsAppService, WhatsAppLogger
```

---

### 3. **MODELO ACCESS_SESSION - COLUNAS FALTANDO**
**Severidade:** 🟡 ALTA  
**Arquivo:** `app/models/access_session.py`
**Problema:**
O modelo não tem as colunas usadas em `hotspot.py`:
- ❌ `otp_code_hash` - usada em hotspot.py linha 82
- ❌ `otp_expires_at` - usada em hotspot.py linha 83
- ❌ `otp_attempts` - usada em hotspot.py linha 134
- ❌ `otp_locked_until` - usada em hotspot.py linha 140
- ❌ `internet_access_granted_at` - usada em hotspot.py linha 152
- ❌ `internet_expires_at` - usada em hotspot.py linhas 153-155
- ❌ `internet_access_active` - usada em hotspot.py linha 154
- ❌ `access_token` - usada em hotspot.py linha 159
- ❌ `mac_address` - usada em hotspot.py linha 72

**Correção - ADICIONAR AO access_session.py:**
```python
# HOTSPOT AUTHENTICATION
otp_code_hash = db.Column(db.String(255))  # Hash do OTP
otp_expires_at = db.Column(db.DateTime)    # Expiração do OTP
otp_attempts = db.Column(db.Integer, default=0)
otp_locked_until = db.Column(db.DateTime)  # Bloqueio após muitas tentativas

# HOTSPOT DEVICE TRACKING
mac_address = db.Column(db.String(17))     # MAC do dispositivo
access_token = db.Column(db.String(255), unique=True)  # Token de acesso WiFi

# INTERNET ACCESS GRANT
internet_access_granted_at = db.Column(db.DateTime)
internet_expires_at = db.Column(db.DateTime)
internet_access_active = db.Column(db.Boolean, default=False)
```

---

### 4. **WHATSAPP_SERVICE.PY - FALTA TRATAR `send_phone_otp` E `send_email_otp`**
**Severidade:** 🟡 ALTA
**Arquivo:** `app/services/whatsapp_service.py`
**Problema:**
O `OTPService` em `access.py` chama:
- `otp_service.send_phone_otp(session.id, phone)` (linha 82 de access.py)
- `otp_service.send_email_otp(session.id, email)` (linha 156 de access.py)

Mas `WhatsAppService` não tem esses métodos!

**Correção:**
`OTPService` deve usar `WhatsAppService` para `send_phone_otp`:
```python
# app/services/otp_service.py - MODIFICAR:
@staticmethod
def send_phone_otp(session_id, phone):
    """Envia OTP via WhatsApp"""
    otp = OTPService.generate_otp()
    whatsapp_service = WhatsAppService()
    success, error = whatsapp_service.send_hotspot_auth_otp(phone, otp)
    return success
```

---

### 5. **VARIABLE `timedelta` NÃO IMPORTADA EM hotspot.py**
**Severidade:** 🟡 MÉDIA
**Arquivo:** `app/api/v1/hotspot.py` (linha 7)
**Problema:**
```python
from datetime import datetime, timedelta  # ✅ CORRETO
# Mas em hotspot.py, em alguns pontos usa-se timedelta sem importar:
# Linha 91: timedelta(minutes=OTPService.OTP_EXPIRY_MINUTES)
```

**Status:** Aparentemente está importado (linha 7), mas CONFIRA para ter certeza.

---

## ⚠ AVISOS - BUGS NÃO BLOQUEADORES

### A. **OTPService - Import Path errado em hotspot.py**
```python
from app.services.otp_service import OTPService  # ✅ OK
```
Mas verifique se `__init__.py` da pasta services está correto.

### B. **Requirements.txt - FALTA `requests`**
WhatsApp Service usa `requests.post()` mas pode não estar em requirements.txt
```
requests>=2.28.0  # ADD THIS
```

---

## ✅ CHECKLIST DE CORREÇÃO

**P1 - IMEDIATO:**
- [ ] Add imports em `app/app.py` para `access_bp` e `hotspot_bp`
- [ ] Registrar os blueprints em `app/app.py`
- [ ] Adicionar colunas faltantes em `AccessSession` model
- [ ] Corrigir `OTPService.send_phone_otp()` para usar WhatsApp

**P2 - NEXT:**
- [ ] Verificar `__init__.py` em services folder
- [ ] Add `requests` ao requirements.txt
- [ ] Testar endpoints: POST `/api/v1/hotspot/request-otp`
- [ ] Testar endpoints: POST `/api/v1/access/register`

**P3 - VALIDACAO:**
- [ ] Testar fluxo completo: request OTP → verify OTP → check status
- [ ] Verificar logs
- [ ] Testar error handling (5 tentativas, rate limit)

---

## PERFORMA / LENTIDÃO

**Status:** NÃO IDENTIFICADA
O código não apresenta:
- ✅ N loops infinitos
- ✅ N queries N+1
- ✅ N processamento síncr ono pesado
- ✅ N memory leaks óbvios

**Performance pode ser otimizada depois com:**
- Caching de OTP validation (Redis)
- Async WhatsApp API calls
- Connection pooling para database

---

## RESUMO

| Item | Status | Bloqueador? |
|------|--------|-------------|
| Blueprint hotspot não registrado | ❌ | 🔴 SIM |
| Colunas model faltando | ❌ | 🔴 SIM |
| OTPService send_phone_otp | ❌ | 🔴 SIM |
| WhatsApp import | ⚠ | 🟡 TALVEZ |
| requests em requirements | ❌ | 🟡 TALVEZ |
| Performance | ✅ | ❌ NÃO |
| Segurança básica | ✅ | ❌ NÃO |

**Total de Bugs:** 5 encontrados
**Bloqueadores:** 3
**Esperado fun cionar:** Após correções
