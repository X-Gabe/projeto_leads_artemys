# Guia de Setup — Projeto Leads Artemys

## Pré-requisitos
- Python 3.10+
- MySQL 8.0+
- pip/venv

## 1. Instalar Dependências

```bash
cd app
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Configurar Banco de Dados

```bash
# Local: criar banco "portal"
mysql -u root -p
CREATE DATABASE portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'portal'@'localhost' IDENTIFIED BY 'portalpwd';
GRANT ALL PRIVILEGES ON portal.* TO 'portal'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

## 3. Configurar Ambiente

```bash
cp .env.example .env
# Editar .env com suas configurações
```

## 4. Executar Migrações (quando Alembic estiver pronto)

```bash
alembic upgrade head
```

## 5. Testar API Localmente

```bash
FLASK_APP=app.app:create_app FLASK_ENV=development flask run --port 8080
```

Testem os endpoints:
- **Healthz**: `GET http://localhost:8080/api/v1/healthz`
- **Start OTP**: `POST http://localhost:8080/api/v1/identity/start`
  - Body: `{"cpf": "123.456.789-00", "phone": "11 99999-9999", "email": "user@example.com"}`
- **Verify OTP**: `POST http://localhost:8080/api/v1/identity/verify`
  - Body: `{"transaction_id": "...", "otp": "123456"}`

## 6. Docker (Opcional)

```bash
docker-compose up -d
```

## Endpoints Implementados

### POST /api/v1/identity/start
Inicia verificação de identidade por OTP.

**Request:**
```json
{
  "cpf": "123.456.789-00",
  "phone": "+55 11 99999-9999",
  "email": "user@example.com" (opcional)
}
```

**Response (201):**
```json
{
  "transaction_id": "abc123...",
  "message": "OTP enviado para +551199999999",
  "expires_in_seconds": 300
}
```

### POST /api/v1/identity/verify
Valida OTP e confirma identidade.

**Request:**
```json
{
  "transaction_id": "abc123...",
  "otp": "123456"
}
```

**Response (200):**
```json
{
  "ok": true,
  "username": "+551199999999",
  "message": "Identidade verificada com sucesso"
}
```

## Frontend (Hotspot Portal)

Copie os arquivos de `/frontend` para o `html-override` do RouterOS HotSpot.

## Próximos Passos
1. Configurar Alembic e migrações
2. Setup Twilio/SendGrid para OTP em SMS/e-mail em produção
3. Implementar integração com User Manager do RouterOS
4. Testes em piloto com MikroTik HotSpot real
