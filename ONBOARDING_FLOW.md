# Trilha de Onboarding do Projeto Leads Artemys - 2 Fases

## Visão Geral

Fluxo simplificado com **2 fases** para onboarding de leads com verificação de telefone e e-mail. Cada fase possui timeout específico para confirmação via OTP.

## Fluxo Sequencial

### FASE 1: Registro Inicial e Verificação de Telefone

**Objetivo**: Coletar dados básicos e validar propriedade do número de telefone

**Dados coletados**:

- Nome completo (mínimo 5 caracteres)
- Telefone (formato: 11 99999-9999 ou +55 11 99999-9999)
- ✅ Consentimento LGPD (obrigatório)

**Fluxo**:

1. Usuário acessa portal e clica em "Criar Conta"
2. Preenche formulário com nome, telefone e aceita consentimento LGPD
3. Clica "Próximo"
4. Sistema cria registro e envia OTP via SMS para o número informado
5. Usuário insere código OTP de 6 dígitos (válido por 5 minutos)
6. Sistema valida OTP e marca `phone_verified = true`
7. Usuário avança para Fase 2

**Endpoints**:

```
# Fase 1a: Registro e envio de OTP
POST /api/v1/access/register
Body: {
  "full_name": "João Silva",
  "phone": "11 99999-9999",
  "lgpd_consent": true
}
Response: {
  "access_id": "abc123",
  "current_phase": 1,
  "message": "OTP enviado para +55 11 99999-9999",
  "expires_in_seconds": 300
}

# Fase 1b: Verificação de OTP do Telefone
POST /api/v1/access/verify-phone
Body: {
  "access_id": "abc123",
  "otp": "123456"
}
Response: {
  "ok": true,
  "current_phase": 2,
  "message": "Telefone verificado! Agora confirme seu e-mail.",
  "token": "token_phase_2"
}
```

### FASE 2: Renovação e Verificação de E-mail

**Objetivo**: Confirmar endereço de e-mail para acesso persistente

**Fluxo**:

1. Usuário vê tela "Renove seu acesso"
2. Clica em "Renovar Acesso" ou insere e-mail manualmente
3. Sistema envia OTP via e-mail (válido por 10 minutos)
4. Usuário insere código OTP de 6 dígitos
5. Sistema valida OTP e marca `email_verified = true`
6. Exibe mensagem de sucesso com 30 minutos de contagem regressiva
7. Sistema redireciona para página de sucesso

**Endpoints**:

```
# Fase 2a: Iniciar renovação de acesso
POST /api/v1/access/renew
Body: {
  "token": "token_phase_2"
}
Response: {
  "transaction_id": 789,
  "email_sent": true,
  "message": "OTP enviado para o e-mail fornecido",
  "expires_in_seconds": 600
}

# Fase 2b: Verificação de OTP do E-mail
POST /api/v1/access/verify-email
Body: {
  "transaction_id": 789,
  "otp": "654321"
}
Response: {
  "ok": true,
  "status": "COMPLETED",
  "message": "Onboarding concluído com sucesso!",
  "session_valid_until": "2024-01-15T10:30:00Z"
}
```

## Estados e Transições

```
FASE 1a: Registro
    ↓ [preenchimento ok]
FASE 1b: OTP Telefone → [timeout/falha] → reenviar OTP
    ↓ [OTP válido]
FASE 2a: Requerer Renovação
    ↓ [clique em renovar]
FASE 2b: OTP E-mail → [timeout/falha] → reenviar OTP
    ↓ [OTP válido]
COMPLETADO ✅
```

## Timeouts e Reentrada

- **Fase 1b (OTP Telefone)**: 5 minutos de validade
- **Fase 2b (OTP E-mail)**: 10 minutos de validade
- Se expirar: usuário pode clicar "Reenviar OTP" na mesma fase
- Se sair/perder a sessão: pode retornar em qualquer fase e recuperar progresso
- Limite de 5 tentativas por OTP

## Banco de Dados

**Tabela `access_session`**:

- `id`: ID único
- `user_id`: FK para `users.id`
- `current_phase`: 1 ou 2
- `phone`: Número de telefone
- `phone_verified`: bool + `phone_verified_at`: timestamp
- `email`: Endereço de e-mail
- `email_verified`: bool + `email_verified_at`: timestamp
- `lgpd_consent`: bool + `lgpd_consent_date`: timestamp + `lgpd_consent_ip`: IP
- `completed_at`: timestamp quando fase 2b completa
- `expires_at`: Expiração da sessão

## Frontend (Portal Cativo)

**Páginas e fluxo**:

- `register.html` — Formulário de registro (Fase 1a)
- `verify-phone.html` — OTP de telefone (Fase 1b)
- `renew.html` — Requerer renovação (Fase 2a)
- `verify-email.html` — OTP de e-mail (Fase 2b)
- `success.html` — Sucesso/redirecionamento com contagem regressiva

**JavaScript modulares**:

- `js/register.js` — Lógica do formulário e submissão
- `js/verify-phone.js` — Timer OTP e validação de telefone
- `js/renew.js` — Lógica de renovação de acesso
- `js/verify-email.js` — Verificação de e-mail com timer
- `js/success.js` — Página de sucesso com contagem regressiva de 30 min
- `js/utils.js` — Utilitários compartilhados (chamadas API, storage, formatação)

## LGPD e Conformidade

✅ Consentimento explícito coletado em Fase 1a ✅ Prova de consentimento armazenada (timestamp + IP) ✅ Opção de revogação disponível pós-onboarding ✅ Retenção: 12 meses após cadastro (configurável) ✅ Direito ao esquecimento: deletar dados do usuário se solicitado

## Melhorias em Relação à Versão Anterior

- **Simplificação**: 4 fases → 2 fases
- **Removídos requisitos de CPF**: Apenas telefone + e-mail
- **API consolidada**: De 20+ endpoints para 5 endpoints
- **Gerenciamento de sessão unificado**: Melhor tracking
- **Código mais limpo**: Menos complexidade
- **Deploy mais rápido**: Arquitetura simplificada
