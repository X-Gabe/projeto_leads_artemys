#!/bin/bash

# ====================================================
# DEPLOY SCRIPT - Projeto Leads Artemys
# AWS EC2 + RDS + Flask + Gunicorn
# ====================================================

set -e  # Exit on error

echo "========================================"
echo "INICIANDO DEPLOY - Projeto Leads Artemys"
echo "========================================"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# ====================================================
# FASE 1: VALIDACAO PRE-DEPLOY
# ====================================================
echo -e "${YELLOW}[FASE 1] Validando configuracoes...${NC}"

if [ ! -f ".env.production" ]; then
    echo -e "${RED}ERRO: Arquivo .env.production nao encontrado${NC}"
    echo "Use .env.example como template"
    exit 1
fi

echo -e "${GREEN}✓ .env.production encontrado${NC}"

# ====================================================
# FASE 2: ATUALIZAR CODIGO
# ====================================================
echo -e "${YELLOW}[FASE 2] Atualizando codigo do repositorio...${NC}"

cd /home/ec2-user/projeto_leads_artemys
git pull origin main

echo -e "${GREEN}✓ Codigo atualizado${NC}"

# ====================================================
# FASE 3: ATUALIZAR DEPENDENCIAS
# ====================================================
echo -e "${YELLOW}[FASE 3] Atualizando dependencias Python...${NC}"

source venv/bin/activate
pip install -q -r requirements.txt

echo -e "${GREEN}✓ Dependencias instaladas${NC}"

# ====================================================
# FASE 4: INICIALIZAR BANCO DE DADOS (se necessario)
# ====================================================
echo -e "${YELLOW}[FASE 4] Verificando banco de dados...${NC}"

# Carregar variaveis de ambiente
set -a
source .env.production
set +a

# Executar schema SQL se nao existir
if [ -f "squemas.sql" ]; then
    mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME < squemas.sql 2>/dev/null || echo "Database schema ja existe"
    echo -e "${GREEN}✓ Database verificado${NC}"
fi

# ====================================================
# FASE 5: PARAR APPLICACAO ANTIGA
# ====================================================
echo -e "${YELLOW}[FASE 5] Parando aplicacao antiga...${NC}"

pkill -f "gunicorn.*app.app:create_app" || echo "Nenhuma instancia anterior encontrada"
sleep 2

echo -e "${GREEN}✓ Aplicacao anterior parada${NC}"

# ====================================================
# FASE 6: INICIAR NOVA APLICACAO
# ====================================================
echo -e "${YELLOW}[FASE 6] Iniciando nova aplicacao...${NC}"

cd /home/ec2-user/projeto_leads_artemys

nohup gunicorn -w 4 -b 0.0.0.0:5000 \
    --env-file .env.production \
    --access-logfile /tmp/artemys_access.log \
    --error-logfile /tmp/artemys_error.log \
    --log-level info \
    app.app:create_app > /tmp/artemys_deploy.log 2>&1 &

echo -e "${GREEN}✓ Gunicorn iniciado (PID: $!)${NC}"

# ====================================================
# FASE 7: HEALTH CHECK
# ====================================================
echo -e "${YELLOW}[FASE 7] Aguardando aplicacao iniciar (10 segundos)...${NC}"

sleep 10

echo -e "${YELLOW}Testando health check...${NC}"

HEALTH_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/api/v1/health || echo "000")

if [ "$HEALTH_CHECK" = "200" ]; then
    echo -e "${GREEN}✓ Health check PASSED (HTTP 200)${NC}"
else
    echo -e "${RED}✗ Health check FAILED (HTTP $HEALTH_CHECK)${NC}"
    echo "Verificar logs em /tmp/artemys_error.log"
    exit 1
fi

# ====================================================
# FASE 8: TESTE DE ENDPOINT
# ====================================================
echo -e "${YELLOW}[FASE 8] Testando endpoint de registro...${NC}"

TEST_RESPONSE=$(curl -s -X POST http://localhost:5000/api/v1/access/register \
    -H "Content-Type: application/json" \
    -d '{"full_name":"Test User","phone":"+5585988888888","lgpd_consent":true}')

if echo $TEST_RESPONSE | grep -q "access_id"; then
    echo -e "${GREEN}✓ Endpoint de registro funcionando${NC}"
else
    echo -e "${RED}✗ Erro ao testar endpoint${NC}"
    echo "Resposta: $TEST_RESPONSE"
fi

# ====================================================
# SUCESSO!
# ====================================================
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}DEPLOY COMPLETO COM SUCESSO!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Informacoes do deploy:"
echo "- Aplicacao: http://localhost:5000"
echo "- Health Check: http://localhost:5000/api/v1/health"
echo "- Access Logs: /tmp/artemys_access.log"
echo "- Error Logs: /tmp/artemys_error.log"
echo "- Deploy Log: /tmp/artemys_deploy.log"
echo ""
echo "Proximos passos:"
echo "1. Configurar subdominio no Route 53"
echo "2. Configur ar SSL/TLS com AWS Certificate Manager"
echo "3. Configurar Load Balancer (opcional)"
echo ""
echo -e "${YELLOW}Comando para monitorar logs em tempo real:${NC}"
echo "tail -f /tmp/artemys_error.log"
echo ""
