# AWS Lambda Deployment Guide - Projeto Leads Artemys

Guia completo e prático para fazer o deploy do Projeto Leads Artemys na AWS Lambda + API Gateway + RDS MySQL.

## 📋 Índice

1. [Pré-requisitos](#pré-requisitos)
2. [Configuração do RDS MySQL](#configuração-do-rds-mysql)
3. [Preparação do Backend](#preparação-do-backend)
4. [Deployment da Lambda](#deployment-da-lambda)
5. [Configuração do API Gateway](#configuração-do-api-gateway)
6. [Deployment do Frontend](#deployment-do-frontend)
7. [Testes e Validação](#testes-e-validação)
8. [Troubleshooting](#troubleshooting)

---

## Pré-requisitos

- [x] Conta AWS ativa (com permissões de RDS, Lambda, API Gateway, S3, IAM)
- [x] AWS CLI v2 configurada e autenticada
- [x] Python 3.10 ou superior
- [x] Arquivo `.env.production` com credenciais
- [x] Projeto funcionando localmente

### Verificar instalação

```bash
aws --version
python --version
pip --version
```

---

## Configuração do RDS MySQL

### Passo 1: Criar Instância RDS

```bash
# Via console AWS ou CLI:
aws rds create-db-instance \
  --db-instance-identifier artemys-leads-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --engine-version 8.0.43 \
  --master-username admin \
  --master-user-password 'SUA_SENHA_SEGURA_AQUI' \
  --allocated-storage 20 \
  --publicly-accessible true \
  --backup-retention-period 7 \
  --region us-east-1
```

### Passo 2: Configurar Security Group

```bash
# Abrir porta 3306 para acesso público (TEMPORÁRIO - apenas para setup)
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxx \
  --protocol tcp \
  --port 3306 \
  --cidr 0.0.0.0/0
```

### Passo 3: Executar Schema SQL

```bash
# Conectar ao banco de dados
mysql -h <RDS-ENDPOINT> -u admin -p

# Executar schema
source schemas.sql
```

### Passo 4: Anotar Credenciais

```
RDS Endpoint: artemys-leads-db.xxxxx.us-east-1.rds.amazonaws.com:3306
Database: portal
Username: admin
Password: SUA_SENHA_AQUI
```

---

## Preparação do Backend

### Passo 1: Atualizar requirements.txt

```bash
# Adicionar Mangum ao final do arquivo
echo "mangum==0.21.0" >> requirements.txt
echo "python-dotenv==1.0.0" >> requirements.txt
```

**requirements.txt atualizado:**
```
Flask==3.0.0
SQLAlchemy==2.0.23
Flask-SQLAlchemy==3.1.1
python-dotenv==1.0.0
requests==2.31.0
Flask-CORS>=3.0.10
mysqlclient  # ou pymysql
structlog
tenacity>=8.2,<9
mangum==0.21.0
```

### Passo 2: Verificar Handler

O arquivo `aws/handler.py` já está criado. Verificar conteúdo:

```python
from mangum import Mangum
from app.app import create_app

app = create_app()
handler = Mangum(app, lifespan="off")
```

### Passo 3: Testar Localmente

```bash
# Instalar Mangum localmente
pip install mangum

# Testar handler
python -c "from aws.handler import handler; print('Handler OK')"
```

---

## Deployment da Lambda

### Passo 1: Preparar Pacote

```bash
# Criar diretório temporário
mkdir -p lambda_package
cd lambda_package

# Instalar dependências
pip install -r ../requirements.txt -t .

# Copiar código da aplicação
cp -r ../app .
cp -r ../frontend .
cp -r ../schemas.sql .
cp ../aws/handler.py .

# Criar ZIP
zip -r ../lambda_deployment.zip .

cd ..
```

### Passo 2: Criar Função Lambda

```bash
# Criar role IAM para Lambda
aws iam create-role \
  --role-name artemys-leads-lambda-role \
  --assume-role-policy-document file://trust-policy.json

# Anexar políticas
aws iam attach-role-policy \
  --role-name artemys-leads-lambda-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole

# Criar função
aws lambda create-function \
  --function-name artemys-leads-api \
  --runtime python3.11 \
  --handler handler.handler \
  --role arn:aws:iam::ACCOUNT-ID:role/artemys-leads-lambda-role \
  --zip-file fileb://lambda_deployment.zip \
  --timeout 60 \
  --memory-size 1024 \
  --environment "Variables={
    DATABASE_URL=mysql+pymysql://admin:PASSWORD@endpoint:3306/portal,
    FLASK_ENV=production,
    FLASK_DEBUG=False,
    SECRET_KEY=your-secret-key-here,
    PORTAL_SECRET=your-portal-secret,
    LOG_LEVEL=INFO
  }"
```

### Passo 3: Configurar VPC (Opcional mas Recomendado)

```bash
# Associar Lambda à mesma VPC do RDS
aws lambda update-function-configuration \
  --function-name artemys-leads-api \
  --vpc-config SubnetIds=subnet-xxxxx,subnet-yyyyy \
  --security-group-ids sg-xxxxx
```

### Passo 4: Testar Lambda

```bash
# Invocar função
aws lambda invoke \
  --function-name artemys-leads-api \
  --payload '{"rawPath": "/api/v1/health", "requestContext": {"http": {"method": "GET"}}}' \
  response.json

cat response.json
```

---

## Configuração do API Gateway

### Passo 1: Criar HTTP API

```bash
# Criar API
aws apigateway create-api \
  --name artemys-leads-api \
  --description "API para Projeto Leads Artemys" \
  --protocol-type HTTP

# Anotar API ID
```

### Passo 2: Integração com Lambda

```bash
# Criar integração
aws apigatewayv2 create-integration \
  --api-id API-ID \
  --integration-type AWS_PROXY \
  --integration-method POST \
  --payload-format-version 2.0 \
  --target arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:ACCOUNT-ID:function:artemys-leads-api/invocations

# Anotar integration ID
```

### Passo 3: Criar Rota Catch-All

```bash
# Criar rota ANY /{proxy+}
aws apigatewayv2 create-route \
  --api-id API-ID \
  --route-key 'ANY /{proxy+}' \
  --target integrations/INTEGRATION-ID
```

### Passo 4: Criar Stage

```bash
# Criar stage de produção
aws apigatewayv2 create-stage \
  --api-id API-ID \
  --stage-name prod \
  --auto-deploy
```

### Passo 5: Obter URL Pública

```bash
# Listar APIs
aws apigatewayv2 get-apis

# URL será: https://API-ID.execute-api.us-east-1.amazonaws.com/prod
```

---

## Deployment do Frontend

### Passo 1: Criar Bucket S3

```bash
aws s3 mb s3://artemys-leads-frontend --region us-east-1
```

### Passo 2: Habilitar Static Website Hosting

```bash
aws s3 website s3://artemys-leads-frontend \
  --index-document register.html \
  --error-document register.html
```

### Passo 3: Upload do Frontend

```bash
aws s3 sync ./frontend s3://artemys-leads-frontend \
  --delete \
  --include "*.html" \
  --include "*.css" \
  --include "*.js" \
  --include "*.jpg" \
  --include "*.png"
```

### Passo 4: Configurar CORS no Frontend (JavaScript)

Atualizar arquivo `frontend/js/config.js`:

```javascript
const API_BASE_URL = 'https://API-ID.execute-api.us-east-1.amazonaws.com/prod';

const API_CONFIG = {
  register: `${API_BASE_URL}/api/v1/access/register`,
  verifyPhone: `${API_BASE_URL}/api/v1/access/verify-phone`,
  renew: `${API_BASE_URL}/api/v1/access/renew`,
  verifyEmail: `${API_BASE_URL}/api/v1/access/verify-email`,
  status: `${API_BASE_URL}/api/v1/access`,
  health: `${API_BASE_URL}/api/v1/health`
};
```

---

## Testes e Validação

### Teste 1: Health Check

```bash
curl https://API-ID.execute-api.us-east-1.amazonaws.com/prod/api/v1/health
```

Resposta esperada:
```json
{"status": "ok"}
```

### Teste 2: Registro de Lead

```bash
curl -X POST https://API-ID.execute-api.us-east-1.amazonaws.com/prod/api/v1/access/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "phone": "+55 11 99999-9999",
    "lgpd_consent": true
  }'
```

### Teste 3: Verificar CloudWatch Logs

```bash
# Ver logs da Lambda
aws logs tail /aws/lambda/artemys-leads-api --follow
```

---

## Troubleshooting

### Erro: "Unable to import module"

**Solução:** Verificar se `handler.py` está no raiz do ZIP

### Erro: "Connection refused" para RDS

**Solução:** 
- Verificar Security Group do RDS
- Lambda e RDS na mesma VPC
- Testar conexão: `mysql -h endpoint -u admin -p`

### Erro: "Timeout after X seconds"

**Solução:**
- Aumentar timeout lambda para 60s
- Verificar performance da query
- Adicionar logs estruturados

### API Gateway retorna erro 502

**Solução:**
- Verificar logs da Lambda em CloudWatch
- Validar resposta do handler (deve ser dict)
- Testar com `aws lambda invoke`

---

## Arquivo trust-policy.json

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

---

## ✅ Checklist Final

- [ ] RDS MySQL criado e testado
- [ ] Database schema executado
- [ ] Lambda function criada
- [ ] API Gateway configurado
- [ ] Frontend deployed no S3
- [ ] Health check respondendo
- [ ] Logs visíveis no CloudWatch
- [ ] CORS configurado
- [ ] Variáveis de ambiente validadas
- [ ] Testes e2e passando

---

**Status:** ✅ Pronto para produção
**Data:** 2025-12-13
**Versão:** 1.0
