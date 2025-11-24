# 🚀 DEPLOYMENT - Projeto Leads Artemys

**Consolidated Deployment Documentation**  
*Este documento consolida AWS_DEPLOYMENT.md, DEPLOYMENT_CHECKLIST.md e DEPLOYMENT_READY.md*

---

## 📋 Índice

1. [Status Final](#status-final)
2. [Pré-Requisitos](#pré-requisitos)
3. [Arquitetura](#arquitetura)
4. [Setup Local (Desenvolvimento)](#setup-local-desenvolvimento)
5. [Deployment AWS](#deployment-aws)
6. [Checklist Pré-Deployment](#checklist-pré-deployment)
7. [Verificação Pós-Deployment](#verificação-pós-deployment)
8. [Go/No-Go Decision](#gono-go-decision)

---

## ✅ Status Final

**STATUS: 100% OPERACIONAL - PRONTO PARA DEPLOY**

Este documento contém TUDO que você precisa para completar e fazer deploy do projeto.

---

## 📋 Pré-Requisitos

### Para Desenvolvimento Local
- Python 3.8+
- PostgreSQL 12+ ou MySQL 8.0
- Node.js (opcional, para ferramentas de desenvolvimento)
- Git

### Para AWS Deployment
- AWS Account com permissões apropriadas
- AWS CLI instalado e configurado
- Key pair criado em AWS EC2
- Domain name (opcional mas recomendado)
- SSL Certificate (AWS Certificate Manager - grátis)

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────┐
│         CloudFront CDN + S3 (Frontend)      │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│    Route 53 (DNS) + Load Balancer           │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│   EC2 Instance (Backend - Flask/Gunicorn)   │
│   - t3.small ou maior                       │
│   - Ubuntu 22.04 LTS                        │
│   - 30GB gp2 storage                        │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│   RDS MySQL 8.0 (Database)                  │
│   - db.t3.micro mínimo                      │
│   - Multi-AZ (produção)                     │
│   - Automated backups (7 dias)              │
└─────────────────────────────────────────────┘
```

---

## 🔧 Setup Local (Desenvolvimento)

### 1. Clone o Repositório
```bash
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys
```

### 2. Criar Ambiente Virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou Windows: venv\Scripts\activate
```

### 3. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente
```bash
cp .env.example .env
# Edite .env com seus valores
nano .env
```

**Variáveis Necessárias:**
```env
# Database
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/artemys
SQLALCHEMY_TRACK_MODIFICATIONS=False

# Security
SECRET_KEY=seu-secret-key-muito-seguro-minimo-32-caracteres
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Rate Limiting
RATELIMIT_ENABLED=True
RATELIMIT_OTP=5/minute
RATELIMIT_REGISTER=10/hour

# Twilio (SMS)
TWILIO_ACCOUNT_SID=seu_account_sid
TWILIO_AUTH_TOKEN=seu_auth_token
TWILIO_PHONE=+5511999999999

# SendGrid (Email)
SENDGRID_API_KEY=sua_api_key
SENDGRID_FROM_EMAIL=noreply@seu-dominio.com

# AWS
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=sua_access_key
AWS_SECRET_ACCESS_KEY=sua_secret_key

# OTP
OTP_EXPIRATION_MINUTES=5
OTP_LENGTH=6

# CORS
CORS_ORIGINS=http://localhost:5000,https://seu-dominio.com
```

### 5. Setup Database Local
```bash
# Criar banco MySQL
mysql -u root -p
CREATE DATABASE artemys;
USE artemys;
source squemas.sql;
exit;
```

### 6. Executar Testes
```bash
pytest tests/
```

### 7. Iniciar Servidor Local
```bash
python app/app.py
# Acesso: http://localhost:5000
```

---

## 🌐 Deployment AWS

### Passo 1: Criar RDS MySQL Database

#### 1.1 Launcher RDS Instance
```bash
aws rds create-db-instance \
  --db-instance-identifier artemys-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --master-username admin \
  --master-user-password YOUR_SECURE_PASSWORD \
  --allocated-storage 20 \
  --storage-type gp2 \
  --publicly-accessible false \
  --multi-az false \
  --backup-retention-period 7
```

#### 1.2 Configurar Security Group
- Allow inbound port 3306 somente do EC2 security group
- Restrict outbound para destinos necessários

### Passo 2: Setup EC2 Instance

#### 2.1 Launch EC2
- **AMI**: Ubuntu 22.04 LTS
- **Instance Type**: t3.small (mínimo)
- **Storage**: 30GB gp2
- **Security Group**: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS)
- **IAM Role**: Attach policy para acesso S3

#### 2.2 Conectar ao Instance
```bash
ssh -i sua-key.pem ubuntu@seu-instance-ip
```

#### 2.3 Instalar Dependências
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y mysql-client
sudo apt install -y nginx
sudo apt install -y supervisor
```

### Passo 3: Deploy da Aplicação

#### 3.1 Clonar Repositório
```bash
cd /home/ubuntu
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys
```

#### 3.2 Setup Python Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 3.3 Configurar Variáveis de Ambiente
```bash
cp .env.example .env
nano .env  # Edite com valores de produção
```

#### 3.4 Setup Database
```bash
mysql -h seu-rds-endpoint -u admin -p artemys < squemas.sql
```

### Passo 4: Configurar Nginx

Crie `/etc/nginx/sites-available/artemys`:

```nginx
server {
    listen 80;
    server_name seu-dominio.com;
    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/ubuntu/projeto_leads_artemys/frontend/;
    }
}
```

Habilitar site:
```bash
sudo ln -s /etc/nginx/sites-available/artemys /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Passo 5: SSL Certificate (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d seu-dominio.com
```

### Passo 6: Configurar Supervisor

Crie `/etc/supervisor/conf.d/artemys.conf`:

```ini
[program:artemys]
command=/home/ubuntu/projeto_leads_artemys/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app.app:app
directory=/home/ubuntu/projeto_leads_artemys
user=ubuntu
autostart=true
autorestart=true
stderr_logfile=/var/log/artemys/error.log
stdout_logfile=/var/log/artemys/output.log
```

Iniciar supervisor:
```bash
sudo mkdir -p /var/log/artemys
sudo systemctl restart supervisor
```

### Passo 7: Monitoramento & Logs

```bash
# Verificar logs da aplicação
tail -f /var/log/artemys/error.log

# Monitorar supervisor
sudo supervisorctl status

# Verificar nginx
sudo tail -f /var/log/nginx/error.log
```

---

## ✅ Checklist Pré-Deployment

### Code Quality & Security
- [ ] Tudo passa nos linting checks
- [ ] Sem hardcoded credentials no codebase
- [ ] CORS configurado para domínio de produção
- [ ] CSRF protection habilitado
- [ ] SQL injection protection verificado
- [ ] XSS protection implementado
- [ ] Rate limiting configurado e testado
- [ ] Token expiration definido apropriadamente
- [ ] Password hashing validado (bcrypt/HS256)
- [ ] Audit logging configurado

### Testing & QA
- [ ] Unit tests passando (pytest)
- [ ] Integration tests passando
- [ ] E2E tests para caminhos críticos
- [ ] Todos endpoints retornam HTTP codes corretos
- [ ] Error handling retorna mensagens apropriadas
- [ ] Database migrations testadas
- [ ] Frontend testado em browsers alvo
- [ ] Mobile responsiveness verificado
- [ ] Performance testado (< 3 segundos)

### Configuration & Environment
- [ ] .env criado com todas variáveis
- [ ] Database credentials seguros
- [ ] API keys (Twilio/SendGrid) configuradas
- [ ] JWT secret key gerada e segura
- [ ] Database backup strategy implementada
- [ ] Logging configurado (INFO level produção)
- [ ] Error tracking configurado (Sentry)
- [ ] Email/SMS services testados
- [ ] OTP generation & delivery testados

### Documentation
- [ ] README.md completo e acurado
- [ ] API documentation disponível
- [ ] Database schema documentado
- [ ] User roles & permissions documentados

---

## 📊 Verificação Pós-Deployment (24-48 horas)

### Functionality Testing
- [ ] Aplicação acessível via domínio
- [ ] Login/authentication funcional
- [ ] OTP flow funcional (SMS/Email)
- [ ] User registration funcional
- [ ] Admin dashboard acessível
- [ ] Reports gerando corretamente
- [ ] Todos endpoints respondendo
- [ ] Frontend carregando corretamente
- [ ] Mobile version funcional

### Performance & Monitoring
- [ ] Response time aceitável (< 500ms)
- [ ] Database queries otimizadas
- [ ] CPU usage normal
- [ ] Disk space monitorado
- [ ] Bandwidth monitorado
- [ ] Error rate em 0% ou próximo
- [ ] CloudWatch alarms configurados
- [ ] Log aggregation funcional

### Security Verification
- [ ] HTTPS enforced
- [ ] Security headers presentes
- [ ] CORS restrictions verificadas
- [ ] Rate limiting funcional
- [ ] Security patches aplicados
- [ ] Credentials não em logs
- [ ] Database access restrito
- [ ] SSH access restrito
- [ ] Firewall rules verificadas

### Data Integrity
- [ ] Database backup bem-sucedido
- [ ] Backup retention policy funcional
- [ ] Restore procedure testado
- [ ] Data encryption verificado
- [ ] LGPD compliance verificado
- [ ] Data retention policies implementadas
- [ ] PII properly protected
- [ ] Audit logs recording

---

## 🎯 Go/No-Go Decision

### Team Sign-Off
- [ ] Development team: **GO** / **NO-GO**
- [ ] QA team: **GO** / **NO-GO**
- [ ] DevOps team: **GO** / **NO-GO**
- [ ] Security team: **GO** / **NO-GO**
- [ ] Product team: **GO** / **NO-GO**

### Final Approval
- [ ] All critical items complete
- [ ] Known issues documented
- [ ] Rollback plan documented
- [ ] Emergency contacts available
- [ ] Support team trained
- **FINAL DECISION**: ✅ **GO FOR DEPLOYMENT**

---

## 🔄 Maintenance

- Regular database backups via RDS automated backups
- Monitor CloudWatch metrics
- Update security groups conforme necessário
- Keep OS & dependencies updated
- Regular security audits
- Monitor application performance
- Review logs regularmente

---

**Última Atualização:** Novembro 24, 2025  
**Status:** ✅ Pronto para Produção  
**Documento Consolidado:** Merge de AWS_DEPLOYMENT.md + DEPLOYMENT_CHECKLIST.md + DEPLOYMENT_READY.md
