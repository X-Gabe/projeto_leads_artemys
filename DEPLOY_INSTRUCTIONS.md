# DEPLOY INSTRUCTIONS - Projeto Leads Artemys

## Status: PRONTO PARA DEPLOY ✓

Todos os bugs foram corrigidos e o OTP Service foi implementado com sua API Twilio (iAxei).

---

## PASSO 1: Preparar Credenciais

### Copiar arquivo .env

```bash
cd /home/ec2-user/projeto_leads_artemys
cp .env.example .env.production
```

### Preencher .env.production com suas credenciais

Editar o arquivo e adicionar:

```env
# Flask
FLASK_APP=app.app:create_app
FLASK_ENV=production
FLASK_DEBUG=False

# Database (RDS MySQL)
DATABASE_URL=mysql+pymysql://admin:SUA_SENHA_RDS@artemys-db.xxxxx.us-east-1.rds.amazonaws.com:3306/artemys_db
DB_HOST=artemys-db.xxxxx.us-east-1.rds.amazonaws.com
DB_USER=admin
DB_PASSWORD=SUA_SENHA_RDS
DB_NAME=artemys_db

# Security
SECRET_KEY=gere_chave_segura_32_caracteres
PORTAL_SECRET=gere_secret_portal

# CORS
PORTAL_ALLOWED_ORIGINS=http://98.93.15.79:5000

# OTP Provider - IAXEI TWILIO
OTP_PROVIDER=iaxei_sms
IAXEI_OTP_API_TOKEN=seu_token_jwt_da_iaxei
IAXEI_OTP_FROM_NUMBER=+55859123456789  # (opcional)

# Logging
LOG_LEVEL=INFO

# Server
BIND_HOST=0.0.0.0
BIND_PORT=5000
```

---

## PASSO 2: Conectar ao EC2 via Session Manager

### No AWS Console:

1. EC2 > Instancias > artemys-server
2. Clique em "Conectar"
3. Selecione aba "Session Manager"
4. Clique em "Conectar"

### Ou via CLI:

```bash
aws ssm start-session --target i-0xxxxxxxx --region us-east-1
```

---

## PASSO 3: Executar Deploy Script

```bash
cd /home/ec2-user/projeto_leads_artemys

# Baixar o script mais recente
git pull origin main

# Dar permissao de execucao
chmod +x DEPLOY_SCRIPT.sh

# Executar deploy
./DEPLOY_SCRIPT.sh
```

### O script vai:

1. ✓ Validar .env.production
2. ✓ Atualizar codigo do git
3. ✓ Instalar dependencias Python
4. ✓ Verificar banco de dados
5. ✓ Parar aplicacao antiga
6. ✓ Iniciar Gunicorn com 4 workers
7. ✓ Health check do endpoint
8. ✓ Testar endpoint de registro

---

## PASSO 4: Verificar Deploy

### Health Check

```bash
curl http://localhost:5000/api/v1/health
```

Esperado: HTTP 200 com resposta JSON

### Testar Endpoint de Registro

```bash
curl -X POST http://localhost:5000/api/v1/access/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Teste User",
    "phone": "+5585988888888",
    "lgpd_consent": true
  }'
```

Esperado: access_id gerado

### Monitorar Logs em Tempo Real

```bash
tail -f /tmp/artemys_error.log
```

---

## PASSO 5: Configurar Route 53 (Subdominio)

### Criar registro DNS para o subdominio

1. AWS Console > Route 53 > Hosted Zones
2. Selecione sua zona (ex: empresa.com.br)
3. Create Record:
   - Name: `portal.empresa.com.br` (ou seu subdominio)
   - Type: `A`
   - Value: `98.93.15.79` (IP do EC2)
   - TTL: 300 (5 minutos)
4. Click "Create Records"

### Aguardar propagacao DNS (~5-10 minutos)

```bash
nslookup portal.empresa.com.br
```

---

## PASSO 6: Configurar SSL/TLS (HTTPS)

### Solicitar certificado no AWS Certificate Manager

1. AWS Console > ACM > Request Certificate
2. Domain name: `portal.empresa.com.br`
3. Validation: DNS
4. Click "Request"
5. Validar ownership via DNS CNAME

### Depois, considere usar:

- **Nginx** como reverse proxy em frente ao Gunicorn
- **AWS Load Balancer (ALB)** para distribuir trafego

---

## PASSO 7: Troubleshooting

### Aplicacao nao inicia

```bash
# Verificar erros
cat /tmp/artemys_error.log

# Testar configuracao
python -c "from app import create_app; app = create_app(); print('OK')"
```

### Erro de conexao com banco de dados

```bash
# Testar conexao MySQL
mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD

# Verificar Security Group do RDS
# Porta 3306 deve estar aberta para EC2
```

### Erro com OTP SMS (iAxei)

```bash
# Verificar token JWT
echo $IAXEI_OTP_API_TOKEN

# Testar API manualmente
curl -X POST https://iaxei-integracao-twilio-develop.iaxeipay.com.br/api/v1/sms \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $IAXEI_OTP_API_TOKEN" \
  -d '{
    "destinatario": "+5585988888888",
    "mensagem": "Teste"
  }'
```

---

## PROXIMOS PASSOS (APOS DEPLOY)

### 1. Configurar Load Balancer
```bash
# AWS Console > ALB > Create Load Balancer
# - Target: EC2 artemys-server:5000
# - Health Check: /api/v1/health
```

### 2. Auto Scaling
```bash
# Auto Scaling Group com minimo 1, maximo 3 instancias
```

### 3. CloudWatch Monitoring
```bash
# Criar alarms para:
# - CPU usage > 80%
# - Error rate > 5%
# - Latencia > 1000ms
```

### 4. Backup Database
```bash
# RDS > Automatic backups: 30 dias
# S3: Backup diario dos logs
```

---

## ROLLBACK (Se necessario)

```bash
# Parar instancia atual
pkill -f gunicorn

# Git reverter para versao anterior
git checkout HEAD~1

# Reiniciar
./DEPLOY_SCRIPT.sh
```

---

## SUPORTE

- Verificar logs: `/tmp/artemys_error.log`
- Health check: `http://localhost:5000/api/v1/health`
- Documentacao: Ver `README.md` e `QUICK_START.md`
- Issues: Abrir issue no GitHub

---

**Data**: 1 de Dezembro de 2025
**Status**: PRONTO PARA PRODUCAO ✓
**Versao**: 1.0
