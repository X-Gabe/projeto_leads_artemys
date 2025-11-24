# GUIA COMPLETO: Deploy Final - Projeto Leads Artemys

**Status**: Infraestrutura 80% pronta - Faltam configuracoes finais e testes
**Data**: 24/11/2025
**Tempo Total Estimado**: 25-30 minutos

---

## INDICE
1. Bloqueador Critico - IAM Role
2. Fase 1 - Deploy da Aplicacao
3. Fase 2 - Inicializar Banco de Dados
4. Fase 3 - Configurar OTP
5. Fase 4 - Iniciar Aplicacao
6. Fase 5 - Validacao Pre-Teste
7. Fase 6 - Testes

---

## BLOQUEADOR CRITICO: IAM Role para Session Manager

STATUS ATUAL: EC2 instance NAO tem IAM role configurada
TEMPO: 5 minutos
IMPACTO: Bloqueia TUDO

### Passo 1: Attach IAM Role

1. AWS Console -> EC2 -> Instancias
2. Selecione artemys-server
3. Clique em Acoes -> Seguranca -> Modificar funcao IAM
4. Opcoes:
   A) Usar role existente com AmazonSSMManagedInstanceCore
   B) Criar nova role:
      - Tipo: EC2
      - Policy: AmazonSSMManagedInstanceCore
      - Nome: artemys-ssm-role
5. Clique em Atualizar
6. Aguarde 2 minutos

### Verificar se funcionou:
AWS Console -> Systems Manager -> Session Manager -> Iniciar Sessao
Voce deve ver artemys-server disponivel

---

## FASE 1: Deploy da Aplicacao (10 minutos)

### Passo 1: Conectar ao EC2

1. AWS Console -> Systems Manager -> Session Manager
2. Iniciar sessao
3. Selecione artemys-server
4. Terminal Linux aberto

### Passo 2: Clonar repositorio

```bash
cd /home/ec2-user
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys
```

### Passo 3: Instalar dependencias Python

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv git mysql-client

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

---

## FASE 2: Inicializar Banco de Dados (5 minutos)

### Passo 1: Recuperar credenciais RDS

1. AWS Console -> RDS -> Databases -> artemys-db
2. Copie:
   - Endpoint: artemys-db.xxxxx.us-east-1.rds.amazonaws.com
   - Port: 3306
   - Master username: admin
   - Password: (recupere ou reset se necessario)
3. Crie database: artemys_db

### Passo 2: Criar arquivo .env.production

```bash
cat > /home/ec2-user/projeto_leads_artemys/.env.production << 'EOF'
# Flask
FLASK_APP=app.app:create_app
FLASK_ENV=production
FLASK_DEBUG=False

# Database (SUBSTITUIR com seus valores)
DATABASE_URL=mysql+pymysql://admin:SENHA_RDS@artemys-db.xxxxx.us-east-1.rds.amazonaws.com:3306/artemys_db

# Security
SECRET_KEY=gerar_chave_segura_minimo_32_caracteres
PORTAL_SECRET=gerar_secret_portal_aqui

# CORS
PORTAL_ALLOWED_ORIGINS=http://98.93.15.79:5000

# OTP Provider
OTP_PROVIDER=aws_sns

# AWS SNS
AWS_REGION=us-east-1
AWS_SNS_TOPIC_ARN=arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:artemys-otp

# Logging
LOG_LEVEL=INFO

# Server
BIND_HOST=0.0.0.0
BIND_PORT=5000
EOF
```

### Passo 3: Executar schema SQL

```bash
cd /home/ec2-user/projeto_leads_artemys

mysql -h artemys-db.xxxxx.us-east-1.rds.amazonaws.com \
      -u admin -p \
      < squemas.sql
```

---

## FASE 3: Configurar OTP (5 minutos)

### Opcao A: AWS SNS (Recomendado - Free Tier)

1. AWS Console -> SNS -> Topics
2. Create Topic: artemys-otp
3. Copie ARN: arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:artemys-otp
4. Adicione em .env.production:
   AWS_SNS_TOPIC_ARN=arn:aws:sns:...

### Opcao B: Twilio (alternativa)

1. Conta em twilio.com
2. Obtenha: ACCOUNT_SID, AUTH_TOKEN, PHONE_NUMBER
3. .env.production:
   OTP_PROVIDER=twilio
   TWILIO_ACCOUNT_SID=seu_sid
   TWILIO_AUTH_TOKEN=seu_token
   TWILIO_PHONE_NUMBER=+55119999999999

### Opcao C: Console (DEV/teste apenas)

1. .env.production:
   OTP_PROVIDER=console
2. OTP aparecera nos logs

---

## FASE 4: Iniciar Aplicacao (2 minutos)

### Passo 1: Instalar Gunicorn

```bash
source venv/bin/activate
pip install gunicorn
```

### Passo 2: Iniciar Flask

```bash
cd /home/ec2-user/projeto_leads_artemys

gunicorn -w 4 -b 0.0.0.0:5000 \
         --env-file .env.production \
         app.app:create_app
```

Ou em background:

```bash
nohup gunicorn -w 4 -b 0.0.0.0:5000 \
      --env-file .env.production \
      app.app:create_app > /tmp/flask.log 2>&1 &
```

---

## FASE 5: Validacao Pre-Teste (3 minutos)

### Passo 1: Verificar saude da aplicacao

De outro computador na internet:

```bash
curl -X GET http://98.93.15.79:5000/health
```

Ou no browser:
http://98.93.15.79:5000/

Esperado: Status 200 OK

### Passo 2: Testar endpoint de registro

```bash
curl -X POST http://98.93.15.79:5000/api/v1/access/register \
     -H "Content-Type: application/json" \
     -d '{"full_name":"Teste","phone":"+5585988888888"}'
```

Esperado: OTP enviado para telefone

---

## FASE 6: Testes com WhatsApp (inicio do teste real)

### Teste 1: Auto-Registro basico

1. Envie mensagem via WhatsApp para botao
2. Receba OTP por SMS
3. Envie codigo OTP
4. Verifique em RDS se usuario foi criado automaticamente

```bash
mysql -h artemys-db.xxxxx -u admin -p artemys_db
SELECT * FROM users WHERE phone = '+558998888888';
```

Esperado: Usuario criado com status 'verified'

### Teste 2: Fluxo completo 2 fases

1. Fase 1: Registro + OTP telefone
2. Fase 2: Renovacao acesso + OTP email
3. Verifique campos updated_at no banco

### Teste 3: Seguranca

- Tente OTP invalida -> Deve rejeitar
- Tente acessar sem verificacao -> Deve bloquear
- Tente OTP expirada -> Deve rejeitar

---

## CRONOGRAMA RESUMIDO

1. IAM Role: 5 min
2. Deploy: 10 min
3. Database: 5 min
4. OTP Setup: 5 min
5. Start App: 2 min
6. Validacao: 3 min
7. Testes: Tempo livre (comece assim que etapas anteriores ok)

TOTAL: 25-30 minutos ate testes iniciados

---

## TROUBLESHOOTING

### Database connection error
```bash
mysql -h artemys-db.xxxxx -u admin -p
# Testar conexao direta
```

### Application nao inicia
```bash
python -c "from app import create_app; create_app()"
journalctl -u artemys -e
```

### OTP nao chega
- Verifique topic ARN SNS
- Verifique permissoes IAM
- Verificar numero de telefone (formato intl)

---

## CHECKLIST FINAL

[ ] IAM Role attached e funcionando
[ ] EC2 acessivel via Session Manager
[ ] Repo clonado
[ ] Python dependencies instaladas
[ ] .env.production criado com credenciais RDS
[ ] Database schema criado
[ ] OTP provider configurado
[ ] Gunicorn iniciado e rodando
[ ] /health endpoint respondendo
[ ] /api/v1/access/register testado
[ ] Usuario auto-registrado em RDS apos OTP
[ ] Testes 2 fases passando
[ ] Testes seguranca passando

Se todos [ ] estao checados, TESTES ESTAO PRONTOS!

---

**Criado por**: Sistema de Deploy Automatico
**Data**: 24/11/2025
**Versao**: 1.0
**Proximas melhorias**: Docker containerization, CI/CD pipeline
