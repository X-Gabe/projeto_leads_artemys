# Trilha de Onboarding do Projeto Leads Artemys

## Visão Geral
Trilha de cadastro com 4 etapas sequenciais para conversão de visitantes em leads verificados. Cada etapa possui timeout de 30 minutos para confirmar via OTP.

## Fluxo Sequencial

### ETAPA 1: Criação de Perfil
**Objetivo**: Coletar dados básicos e obter consentimento LGPD

**Dados coletados**:
- Nome completo (mínimo 5 caracteres)
- Telefone (formato: 11 99999-9999 ou +55 11 99999-9999)
- ✅ Consentimento LGPD (obrigatório)

**Fluxo**:
1. Usuário acessa portal e clica em "Criar Conta"
2. Preenche formulário com nome e telefone
3. Marca checkbox de consentimento LGPD
4. Clica "Próximo"
5. Sistema cria registro em `users` e `onboarding_progress`
6. Usuário avança para Etapa 2

**Endpoint**:
```
POST /api/v1/onboarding/step1

Body:
{
  "full_name": "João Silva",
  "phone": "11 99999-9999",
  "lgpd_consent": true
}

Response:
{
  "onboarding_id": 123,
  "current_step": 1,
  "description": "Crie sua conta...",
  "message": "Etapa 1 completa! Próximo: confirme seu telefone via OTP"
}
```

---

### ETAPA 2: Verificação de Telefone
**Objetivo**: Confirmar propriedade do número de telefone via OTP
**Prazo**: 30 minutos

**Fluxo**:
1. Usuário vê tela "Confirme seu telefone"
2. Clica em "Enviar OTP"
3. Sistema envia código 6 dígitos via SMS
4. Usuário insere o código
5. Sistema valida e marca `phone_verified = true`
6. Avança para Etapa 3

**Endpoints**:
```
# Enviar OTP
POST /api/v1/onboarding/{id}/step2-send-otp

Response:
{
  "transaction_id": 123,
  "message": "OTP enviado para +5511999999999",
  "expires_in_seconds": 1800
}

# Verificar OTP
POST /api/v1/onboarding/{id}/step2-verify

Body:
{
  "otp": "123456"
}

Response:
{
  "ok": true,
  "current_step": 3,
  "description": "Confirme seu e-mail via OTP...",
  "message": "Telefone verificado! Agora confirme seu e-mail."
}
```

---

### ETAPA 3: Verificação de E-mail
**Objetivo**: Confirmar endereço de e-mail via OTP
**Prazo**: 30 minutos

**Fluxo**:
1. Usuário vê tela "Confirme seu e-mail"
2. Insere e-mail (ou confirma sugerido)
3. Clica em "Enviar OTP"
4. Sistema envia código via e-mail
5. Usuário insere código
6. Sistema marca `email_verified = true`
7. Avança para Etapa 4

---

### ETAPA 4: Verificação de CPF
**Objetivo**: Confirmar CPF via OTP
**Prazo**: 30 minutos

**Fluxo**:
1. Usuário vê tela "Confirme seu CPF"
2. Insere CPF (111.444.777-35)
3. Sistema valida dígitos verificadores
4. Clica em "Enviar OTP"
5. Código enviado via SMS
6. Usuário insere código
7. Sistema marca `cpf_verified = true` e `current_step = 5` (COMPLETED)
8. Exibe mensagem de sucesso

---

## Estados e Transições

```
STEP 1 (Profile)
    ↓ [preenchimento ok]
STEP 2 (OTP Telefone) → [timeout/falha] → reenviar OTP
    ↓ [OTP valido]
STEP 3 (OTP E-mail) → [timeout/falha] → reenviar OTP  
    ↓ [OTP valido]
STEP 4 (OTP CPF) → [timeout/falha] → reenviar OTP
    ↓ [OTP valido]
STEP 5 (COMPLETED) ✅
```

## Timeouts e Reentrada

- **Etapas 2, 3, 4**: 30 minutos de validade do OTP
- Se expirar: usuário pode clicar "Reenviar OTP" na mesma etapa
- Se sair/perder a sessão: pode retornar em qualquer etapa e recuperar progresso
- Limite de 5 tentativas por OTP

## Banco de Dados

**Tabela `onboarding_progress`**:
- `id`: ID único
- `user_id`: FK para `users.id`
- `current_step`: 1-5
- `current_step_expires_at`: Timeout para OTP
- `lgpd_consent`: bool
- `phone_verified`: bool + `phone_verified_at`: timestamp
- `email_verified`: bool + `email_verified_at`: timestamp
- `cpf_verified`: bool + `cpf_verified_at`: timestamp
- `completed_at`: timestamp quando step 5

## Frontend (Portal Cativo)

Páginas correspondentes:
- `step1.html` — Formulário de perfil
- `step2.html` — OTP de telefone
- `step3.html` — OTP de e-mail
- `step4.html` — OTP de CPF
- `step5.html` — Sucesso/redirecionamento

## LGPD e Conformidade

✅ Consentimento explícito coletado em Step 1
✅ Prova de consentimento armazenada (timestamp + IP)
✅ Opção de revogação disponível pós-onboarding
✅ Retenção: 12 meses após cadastro (configurável)
✅ Direito ao esquecimento: deletar dados do usuário se solicitado
