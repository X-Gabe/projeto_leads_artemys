# QUICK START - 5 MINUTOS INICIAIS

> LEA PRIMEIRO: **DEPLOY_FINAL_CHECKLIST.md** para guia completo!

Este arquivo e um TL;DR (muito resumido) para nao espertos.

## O QUE VOCE PRECISA FAZER AGORA

### PASSO 1: UNBLOCK THE IAM ROLE (5 min) - CRITICO!

1. AWS Console -> EC2 -> Instancias
2. Clique em `artemys-server`  
3. Acoes -> Seguranca -> Modificar funcao IAM
4. **Optar por uma das opcoes**:
   - **A (RAPIDO)**: Escolher role existente com `AmazonSSMManagedInstanceCore`
   - **B (NOVA ROLE)**: IAM -> Roles -> New -> EC2 -> Attach `AmazonSSMManagedInstanceCore` -> Name: `artemys-ssm-role`
5. Atualizar
6. **AGUARDE 2 MINUTOS** para sincronizacao
7. Verificar: AWS Console -> Systems Manager -> Session Manager -> Ver se `artemys-server` aparece

**Se isto nao funcionar, TODA INFRAESTRUTURA ESTA BLOQUEADA!**

---

### PASSO 2: DEPLOY (apos IAM Role estar ok)

```bash
# Conectar no EC2
AWS Console -> Systems Manager -> Session Manager -> Iniciar Sessao -> artemys-server

# Clone
cd /home/ec2-user
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys

# Install
sudo apt update && sudo apt install -y python3-pip python3-venv git mysql-client
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

### PASSO 3: CONFIGURAR AMBIENTE

```bash
# Ir para RDS no AWS Console
# Copiar endpoint, usuario admin, password

# Editar .env.production
cat > /home/ec2-user/projeto_leads_artemys/.env.production << 'EOF'
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=mysql+pymysql://admin:SENHA@artemys-db.xxxxx.us-east-1.rds.amazonaws.com:3306/artemys_db
SECRET_KEY=seu_secret_32_chars_aqui
PORTAL_SECRET=seu_portal_secret_aqui
PORTAL_ALLOWED_ORIGINS=http://98.93.15.79:5000
OTP_PROVIDER=console
LOG_LEVEL=INFO
BIND_HOST=0.0.0.0
BIND_PORT=5000
EOF
```

---

### PASSO 4: BANCO DE DADOS

```bash
mysql -h artemys-db.xxxxx.us-east-1.rds.amazonaws.com \
      -u admin -p \
      < /home/ec2-user/projeto_leads_artemys/squemas.sql
```

---

### PASSO 5: START

```bash
source venv/bin/activate
pip install gunicorn

# Em foreground (para debug)
gunicorn -w 4 -b 0.0.0.0:5000 --env-file .env.production app.app:create_app

# Ou em background
nohup gunicorn -w 4 -b 0.0.0.0:5000 --env-file .env.production app.app:create_app > /tmp/flask.log 2>&1 &
```

---

### PASSO 6: TESTAR

```bash
curl http://98.93.15.79:5000/health
curl -X POST http://98.93.15.79:5000/api/v1/access/register \
     -H "Content-Type: application/json" \
     -d '{"full_name":"Test","phone":"+5585988888888"}'
```

---

## PROBLEMAS? TROUBLESHOOT

**EC2 nao aparece em Session Manager?**
- IAM Role nao foi attached corretamente
- Aguarde mais 2 minutos
- Refresh a pagina

**Conexao RDS falha?**
```bash
mysql -h artemys-db.xxxxx -u admin -p
# Testar direto
```

**Flask nao inicia?**
```bash
python -c "from app import create_app; create_app()"
journalctl -u artemys -e
```

---

## PROXIMOS PASSOS

✅ Se passou pelos 6 passos acima, veja:
- **DEPLOY_FINAL_CHECKLIST.md** para:
  - Configurar OTP (Twilio, AWS SNS, etc)
  - Setup Systemd service
  - Testes completos
  - Auto-registro WhatsApp

---

**Tempo esperado**: 25-30 min do Passo 1 ate testes operacionais

**Status de Infraestrutura**:
- EC2: ✅ Running (98.93.15.79)
- RDS: ✅ Created (artemys-db)
- Security Groups: ✅ Configured
- SSH Key: ✅ Created  
- IAM Role: ❌ PRECISA FAZER AGORA!

Boa sorte!
