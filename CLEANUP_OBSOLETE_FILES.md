# Limpeza de Arquivos Obsoletos

## Descrição

Este documento lista os arquivos do diretório `/frontend` que devem ser deletados pois foram substituídos pela nova arquitetura 2-fases de acesso Wi-Fi.

## Arquivos a Deletar

Os seguintes arquivos podem ser removidos do repositório pois foram substituídos por uma estrutura mais limpa e simplificada:

### 1. **step1.html** ❌ DELETAR
- **Motivo:** Substituído por `register.html`
- **Novo uso:** `frontend/register.html` - Formulário de registro inicial
- **Tamanho:** ~3 KB
- **Caminho:** `frontend/step1.html`

### 2. **step2.html** ❌ DELETAR
- **Motivo:** Substituído por `verify-phone.html`
- **Novo uso:** `frontend/verify-phone.html` - Verificação OTP por telefone
- **Tamanho:** ~2 KB
- **Caminho:** `frontend/step2.html`

### 3. **step3.html** ❌ DELETAR
- **Motivo:** Substituído por `verify-email.html`
- **Novo uso:** `frontend/verify-email.html` - Verificação OTP por email
- **Notas:** No fluxo antigo era para email na etapa 3; no novo fluxo é apenas para renovação
- **Tamanho:** ~2 KB
- **Caminho:** `frontend/step3.html`

### 4. **step4.html** ❌ DELETAR
- **Motivo:** Verificação de CPF foi removida da arquitetura
- **Razão da remoção:** Simplificação do fluxo de 4 para 2 fases
- **Tamanho:** ~2 KB
- **Caminho:** `frontend/step4.html`

### 5. **step5.html** ❌ DELETAR
- **Motivo:** Substituído por `success.html` (versão melhorada)
- **Novo uso:** `frontend/success.html` - Página de sucesso com timer e notificações
- **Tamanho:** ~2 KB
- **Caminho:** `frontend/step5.html`

## Arquivos a Manter ✅

Os seguintes arquivos devem ser mantidos:

### Frontend HTML
- ✅ `frontend/register.html` - NOVO (13 min atrás)
- ✅ `frontend/verify-phone.html` - NOVO (12 min atrás)
- ✅ `frontend/renew.html` - NOVO (11 min atrás)
- ✅ `frontend/verify-email.html` - NOVO (11 min atrás)
- ✅ `frontend/success.html` - NOVO (10 min atrás)

### Páginas Genéricas (revisar uso)
- ⚠️ `frontend/index.html` - Landing page (verificar se está em uso)
- ⚠️ `frontend/login.html` - Login (verificar se necessário)
- ⚠️ `frontend/logout.html` - Logout (verificar se necessário)
- ⚠️ `frontend/alogin.html` - Admin login? (verificar se necessário)
- ⚠️ `frontend/flogin.html` - Forgotten login? (verificar se necessário)
- ⚠️ `frontend/error.html` - Página de erro (manter para tratamento genérico)
- ⚠️ `frontend/status.html` - Status (será substituída pela API /status)

### Estrutura de Pastas
- ✅ `frontend/css/` - Estilos (manter)
- ✅ `frontend/js/` - JavaScript (manter, criar novos arquivos)

## Instruções para Limpeza

### Opção 1: Deletar via CLI (Git)

```bash
cd projeto_leads_artemys

# Deletar arquivos obsoletos
git rm frontend/step1.html
git rm frontend/step2.html
git rm frontend/step3.html
git rm frontend/step4.html
git rm frontend/step5.html

# Fazer commit
git commit -m "chore: remove obsolete step files from 4-phase architecture

- Removed step1.html (replaced by register.html)
- Removed step2.html (replaced by verify-phone.html)
- Removed step3.html (replaced by verify-email.html)
- Removed step4.html (CPF verification removed)
- Removed step5.html (replaced by success.html)

Reason: Migrated to new 2-phase Wi-Fi access architecture"

# Push
git push origin main
```

### Opção 2: Deletar via GitHub Web UI

1. Navegar até cada arquivo em `https://github.com/X-Gabe/projeto_leads_artemys/blob/main/frontend/{filename}`
2. Clicar no ícone de lápis (edit)
3. Usar atalho `Ctrl+a` para selecionar todo o conteúdo
4. Deletar todo o conteúdo ou usar a opção "Delete this file" no GitHub
5. Fazer commit com mensagem apropriada

## Resumo de Mudanças

| Arquivo Antigo | Novo Arquivo | Status |
|---|---|---|
| step1.html | register.html | ✅ Substituído |
| step2.html | verify-phone.html | ✅ Substituído |
| step3.html | verify-email.html | ✅ Substituído |
| step4.html | ❌ Removido | ✅ Arquitetura simplificada |
| step5.html | success.html | ✅ Substituído |

## Notas Importantes

- 📌 **Backup:** Esses arquivos estão no histórico do Git, sempre podem ser recuperados
- 🔍 **Busca:** Antes de deletar, verificar se há referências a esses arquivos em:
  - Documentação
  - Links diretos em outros arquivos
  - Código JavaScript/backend que referenciam URLs
- ⚠️ **Atenção:** Certifique-se de que ninguém está usando essas páginas antes de deletar
- 📝 **Logging:** Todos os aquivos foram mapeados em `/CLEANUP_OBSOLETE_FILES.md` para referência futura

## Próximos Passos

Após deletar os arquivos obsoletos:

1. ✅ Criar arquivos JavaScript para os novos componentes
   - `frontend/js/register.js`
   - `frontend/js/verify-phone.js`
   - `frontend/js/renew.js`
   - `frontend/js/verify-email.js`
   - `frontend/js/success.js`

2. ✅ Revisar páginas genéricas
   - `index.html`, `login.html`, `logout.html`
   - Decidir quais manter ou deletar

3. ✅ Atualizar referências no backend
   - Verificar se há rotas Flask que servem os arquivos deletados

4. ✅ Testar fluxo completo

