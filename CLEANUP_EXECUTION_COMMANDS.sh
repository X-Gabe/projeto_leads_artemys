#!/bin/bash

# ============================================================================
# CLEANUP EXECUTION COMMANDS - Projeto Leads Artemys
# ============================================================================
# 
# Este script contém TODOS os comandos Git necessários para limpar o
# repositório de arquivos obsoletos, duplicatas e componentes desnecessários.
#
# INSTRUÇÕES DE USO:
# ================
# 1. Copie todos os comandos deste arquivo
# 2. Abra seu terminal no diretório do projeto
# 3. Execute cada comando sequencialmente
# 4. Teste o aplicativo após cada limpeza
# 5. Faça push dos changesg após cada batch de deletions
#
# ============================================================================

# FASE 1: DELETAR ENDPOINTS OBSOLETOS DO BACKEND
# ============================================================================
# Estes endpoints foram substituídos pela nova arquitetura 2-fases

echo "========================================"
echo "FASE 1: Deletando endpoints obsoletos"
echo "========================================"

# Deletar endpoint onboarding antigo (steps 1-2)
git rm app/api/v1/onboarding.py
echo "✓ Deletado: app/api/v1/onboarding.py"

# Deletar endpoint onboarding steps 3-4
git rm app/api/v1/onboarding_steps34.py
echo "✓ Deletado: app/api/v1/onboarding_steps34.py"

# Fazer commit de Fase 1
git commit -m "chore: remove obsolete onboarding endpoints

- Removed app/api/v1/onboarding.py (replaced by access.py)
- Removed app/api/v1/onboarding_steps34.py (CPF verification removed)

Reason: Migrated to new 2-phase Wi-Fi access architecture"

echo "✓ FASE 1 Concluída e Commitada"

# FASE 2: DELETAR JAVASCRIPT ANTIGO
# ============================================================================
# app.js é um arquivo genérico antigo que será substituído por files específicos

echo ""
echo "========================================"
echo "FASE 2: Deletando JavaScript antigo"
echo "========================================"

# Deletar app.js antigo
git rm frontend/js/app.js
echo "✓ Deletado: frontend/js/app.js"

# Fazer commit de Fase 2
git commit -m "chore: remove old generic app.js

- Removed frontend/js/app.js (outdated generic file)

Reason: Will be replaced by specific files for 2-phase architecture
(register.js, verify-phone.js, renew.js, verify-email.js, success.js)"

echo "✓ FASE 2 Concluída e Commitada"

# FASE 3: REVISAR ARQUIVOS QUE REQUEREM CONSOLIDAÇÃO
# ============================================================================
echo ""
echo "========================================"
echo "FASE 3: Arquivos para Revisão Manual"
echo "========================================"

echo ""
echo "Os seguintes arquivos requerem REVISÃO MANUAL:"
echo ""
echo "1. app/api/v1/sessions.py"
echo "   - Verificar se é duplicata do novo modelo AccessSession"
echo "   - Se duplicado, consolidar ou deletar"
echo ""
echo "2. app/api/v1/identity.py"
echo "   - Verificar se ainda é necessário na nova arquitetura"
echo "   - Se não usado, considerar deletar"
echo ""
echo "3. app/api/v1/consent.py"
echo "   - Verificar se não há duplicação com lógica em access.py"
echo "   - Se funcionalidade duplicada, consolidar"
echo ""
echo "4. frontend/index.html, login.html, logout.html"
echo "   - Verificar uso na nova arquitetura 2-fases"
echo "   - Se obsoleto, considerar deletar"
echo ""
echo "5. frontend/alogin.html, flogin.html"
echo "   - Verificar se são admin/forgotten login pages"
echo "   - Se não utilizados, considerar deletar"
echo ""
echo "6. frontend/status.html"
echo "   - Será substituída pela API GET /api/v1/access/{id}/status"
echo "   - Pode ser deletada após implementação da API"
echo ""
echo "7. ONBOARDING_FLOW.md"
echo "   - Atualizar documentação para refletir novo fluxo 2-fases"
echo ""

# FASE 4: CONSOLIDAÇÃO DE CÓDIGO (MANUAL)
# ============================================================================
echo ""
echo "========================================"
echo "FASE 4: Consolidação Manual"
echo "========================================"
echo ""
echo "Após revisar os arquivos acima, execute:"
echo ""
echo "# Se consolidar sessions.py:"
echo "git rm app/api/v1/sessions.py"
echo "git commit -m \"chore: consolidate sessions.py into AccessSession model\""
echo ""
echo "# Se deletar identity.py:"
echo "git rm app/api/v1/identity.py"
echo "git commit -m \"chore: remove identity.py (obsolete endpoint)\""
echo ""
echo "# Se consolidar consent.py:"
echo "git rm app/api/v1/consent.py"
echo "git commit -m \"chore: consolidate consent logic into access.py\""
echo ""

# FASE 5: FAZER PUSH
# ============================================================================
echo ""
echo "========================================"
echo "FASE 5: Push para Main"
echo "========================================"
echo ""
echo "Para fazer push de todas as mudanças:"
echo ""
echo "git push origin main"
echo ""
echo "✓ Todos os commits foram feitos localmente"
echo "✓ Faça push quando estiver pronto"
echo ""

# RESUMO
# ============================================================================
echo "========================================"
echo "RESUMO DE LIMPEZA"
echo "========================================"
echo ""
echo "✓ Deletados (automático):"
echo "  - app/api/v1/onboarding.py"
echo "  - app/api/v1/onboarding_steps34.py"
echo "  - frontend/js/app.js"
echo ""
echo "⚠️  Revisar (manual):"
echo "  - app/api/v1/sessions.py"
echo "  - app/api/v1/identity.py"
echo "  - app/api/v1/consent.py"
echo "  - frontend HTML files (index, login, logout, alogin, flogin, status)"
echo "  - ONBOARDING_FLOW.md (documentação)"
echo ""
echo "============= FIM =============="
