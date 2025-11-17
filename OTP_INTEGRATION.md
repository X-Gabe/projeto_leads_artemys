# OTP Integration Guide

## Overview

Este documento descreve como integrar os provedores OTP (One-Time Password) para enviar codigos via SMS (Twilio) e Email (SendGrid).

## SMS via Twilio

### Configuracao Inicial

1. **Criar conta Twilio**
   - Acesse https://www.twilio.com/console
   - Registre-se ou faça login
   - Obtenha seus credenciais:
     - `ACCOUNT_SID`
     - `AUTH_TOKEN`
     - Numero telefone Twilio (ex: +5511999999999)

2. **Configurar .env**
   ```
   TWILIO_ACCOUNT_SID=your-account-sid
   TWILIO_AUTH_TOKEN=your-auth-token
   TWILIO_FROM_NUMBER=+5511999999999
   ```

### Implementacao

O OTPService ja tem suporte para Twilio. Exemplo de uso:

```python
from app.services.otp_service import OTPService

otp_service = OTPService()
otp_code = otp_service.generate_otp()  # Gera codigo 6 digitos
otp_service.send_sms(
    phone_number="+5511999999999",
    message=f"Seu codigo de verificacao e: {otp_code}"
)
```

## Email via SendGrid

### Configuracao Inicial

1. **Criar conta SendGrid**
   - Acesse https://sendgrid.com/
   - Registre-se ou faça login
   - Crie uma API Key em Settings > API Keys

2. **Configurar .env**
   ```
   SENDGRID_API_KEY=your-api-key
   SENDGRID_FROM_EMAIL=noreply@artemys.com
   ```

### Implementacao

Exemplo de envio de OTP via email:

```python
from app.services.otp_service import OTPService

otp_service = OTPService()
otp_code = otp_service.generate_otp()
otp_service.send_email(
    email="user@example.com",
    subject="Codigo de Verificacao",
    body=f"Seu codigo de verificacao e: {otp_code}. Valido por 30 minutos."
)
```

## Endpoints Onboarding com OTP

### Step 1: Profile Creation (POST /api/v1/onboarding)

```bash
curl -X POST http://localhost:5000/api/v1/onboarding \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "+5511999999999",
    "email": "john@example.com",
    "lgpd_consent": true
  }'
```

Resposta:
```json
{
  "onboarding_id": "abc123def456",
  "current_step": 2,
  "message": "Perfil criado. Confirme seu telefone."
}
```

### Step 2: Phone OTP Verification

**2a. Enviar OTP para telefone (POST /api/v1/onboarding/{id}/step2-send-otp)**

```bash
curl -X POST http://localhost:5000/api/v1/onboarding/abc123def456/step2-send-otp \
  -H "Content-Type: application/json"
```

Resposta:
```json
{
  "ok": true,
  "message": "Codigo enviado para seu telefone",
  "expires_in": 1800
}
```

**2b. Verificar OTP (POST /api/v1/onboarding/{id}/step2-verify)**

```bash
curl -X POST http://localhost:5000/api/v1/onboarding/abc123def456/step2-verify \
  -H "Content-Type: application/json" \
  -d '{"otp": "123456"}'
```

Resposta (sucesso):
```json
{
  "ok": true,
  "current_step": 3,
  "message": "Telefone verificado. Confirme seu email."
}
```

### Step 3: Email OTP Verification

Seguir o mesmo padrao que Step 2:
- POST `/api/v1/onboarding/{id}/step3-send-otp`
- POST `/api/v1/onboarding/{id}/step3-verify`

### Step 4: CPF OTP Verification

**4a. Enviar OTP para CPF (POST /api/v1/onboarding/{id}/step4-send-otp)**

```bash
curl -X POST http://localhost:5000/api/v1/onboarding/abc123def456/step4-send-otp \
  -H "Content-Type: application/json" \
  -d '{"cpf": "12345678901"}'
```

**4b. Verificar OTP (POST /api/v1/onboarding/{id}/step4-verify)**

```bash
curl -X POST http://localhost:5000/api/v1/onboarding/abc123def456/step4-verify \
  -H "Content-Type: application/json" \
  -d '{"otp": "123456"}'
```

## Status Verification

Verificar status do onboarding:

```bash
curl http://localhost:5000/api/v1/onboarding/abc123def456/status
```

Resposta:
```json
{
  "onboarding_id": "abc123def456",
  "current_step": 5,
  "description": "Cadastro completo",
  "verified_fields": {
    "lgpd_consent": true,
    "phone_verified": true,
    "email_verified": true,
    "cpf_verified": true
  },
  "completed_at": "2025-11-17T04:30:00Z",
  "is_expired": false
}
```

## Error Handling

Erros comuns e como tratá-los:

### Invalid CPF Format
```json
{
  "error": "Invalid CPF format",
  "message": "CPF deve conter 11 digitos",
  "status": 400
}
```

### OTP Expired
```json
{
  "error": "OTP expired",
  "message": "Codigo expirou. Solicite um novo codigo.",
  "status": 400
}
```

### Max Attempts Exceeded
```json
{
  "error": "Max attempts exceeded",
  "message": "Voce excedeu o limite de tentativas. Tente novamente mais tarde.",
  "status": 429
}
```

## Testing

### Mock OTP Service para Desenvolvimento

Para testar sem enviar SMS/Email reais:

```python
import os
os.environ['MOCK_OTP'] = 'true'

# Todos os codigos OTP serao: 111111
```

### Twilio Test Credentials

Use as credenciais de teste do Twilio:
- `ACCOUNT_SID=ACaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`
- `AUTH_TOKEN=your_twilio_auth_token`

## LGPD Compliance

Todos os dados de OTP sao:
- **Hashed** antes de armazenamento
- **Deletados** apos 30 dias
- **Rastreados** com timestamp de criacao
- **Associados** ao consentimento LGPD do usuario

## Security Considerations

1. **OTP Length**: Minimo 6 digitos
2. **OTP Timeout**: 30 minutos max por step
3. **Max Attempts**: 5 tentativas maximo
4. **Rate Limiting**: Implementar rate limiting por IP
5. **HTTPS Only**: Usar HTTPS em producao
6. **API Keys**: Manter em variables de ambiente

## Next Steps

1. Configurar Twilio e SendGrid
2. Atualizar arquivo .env
3. Testar endpoints com curl ou Postman
4. Integrar com frontend
5. Depliar para staging
