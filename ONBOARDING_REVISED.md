# Fluxo de Onboarding Revisado - Leads Artemys

## Visao Geral

Fluxo simplificado de acesso a internet com autenticacao rapida e notificacoes de expiracao.

## Mudancas Principais

### Antes: 4 Etapas Completas
- Step 1: Cadastro de perfil
- Step 2: Verificacao de telefone (OTP)
- Step 3: Verificacao de email (OTP)
- Step 4: Verificacao de CPF (OTP)
- **Problema**: Muito longo, especialmente para uso em portal cativo Wi-Fi

### Agora: 2 Etapas Principais
1. **Cadastro Inicial** - Coleta dados e autentica telefone
2. **Verificacao de Email** - Apenas quando tempo expirar

---

## Novo Fluxo de Autenticacao

### FASE 1: Acesso Inicial (30 minutos)

```
Usuario acessa portal Wi-Fi
    |
    v
[Tela de Cadastro]
    ├─ Nome completo (obrigatorio)
    ├─ Numero telefone (obrigatorio) 
    ├─ Email (obrigatorio)
    └─ LGPD Consent (obrigatorio)
    |
    v
[Enviar OTP para Telefone]
    |
    v
[Usuario recebe SMS com codigo]
    |
    v
[Inserir codigo OTP (6 digitos)]
    |
    v
[OTP Validado]
    |
    v
*** USUARIO JA PODE USAR INTERNET ***
Internet ativa por 30 minutos
Email marcado como PENDENTE no banco
```

### FASE 2: Renovacao (Quando tempo expirar)

```
[Timer chega a 0]
    |
    v
[Notificacao enviada ao usuario]
    |
    v
[Usuario clica na notificacao]
    |
    v
[Redirecionado para tela de renovacao]
    |
    v
[Tela de Verificacao de Email]
    ├─ Email ja preenchido (read-only)
    └─ Enviar OTP
    |
    v
[Usuario recebe email com codigo]
    |
    v
[Inserir codigo OTP]
    |
    v
[OTP Validado]
    |
    v
*** INTERNET RENOVADA ***
Internet ativa por mais 30 minutos
```

---

## Banco de Dados

### Tabela: access_sessions
```sql
CREATE TABLE access_sessions (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(255) NOT NULL,
    
    -- Status de autenticacao
    phone_verified BOOLEAN DEFAULT FALSE,
    phone_verified_at TIMESTAMP,
    email_verified BOOLEAN DEFAULT FALSE,
    email_verified_at TIMESTAMP,
    
    -- Controle de acesso
    internet_active BOOLEAN DEFAULT FALSE,
    internet_expires_at TIMESTAMP,
    
    -- LGPD
    lgpd_consent BOOLEAN DEFAULT FALSE,
    lgpd_consent_at TIMESTAMP,
    lgpd_consent_ip VARCHAR(45),
    
    -- Auditoria
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_renewal_at TIMESTAMP
);
```

---

## Endpoints API

### 1. POST /api/v1/access/register
Cadastra usuario e inicia autenticacao por telefone

**Request:**
```json
{
    "name": "João Silva",
    "phone": "+5511999999999",
    "email": "joao@example.com",
    "lgpd_consent": true
}
```

**Response:**
```json
{
    "access_id": "abc123def456",
    "phone_masked": "+55 11 9999-9999",
    "message": "Codigo enviado para seu telefone",
    "expires_in": 600
}
```

### 2. POST /api/v1/access/{id}/verify-phone
Verifica OTP do telefone

**Request:**
```json
{
    "otp": "123456"
}
```

**Response (Sucesso):**
```json
{
    "ok": true,
    "message": "Telefone verificado! Sua internet esta ativa por 30 minutos.",
    "internet_expires_at": "2025-11-17T14:30:00Z",
    "internet_active": true
}
```

### 3. POST /api/v1/access/{id}/renew-request
Solicita renovacao quando internet expirar

**Request:**
```json
{}
```

**Response:**
```json
{
    "email_masked": "jo***@example.com",
    "message": "Codigo enviado para seu email",
    "expires_in": 600
}
```

### 4. POST /api/v1/access/{id}/verify-email
Verifica OTP do email e renova acesso

**Request:**
```json
{
    "otp": "654321"
}
```

**Response (Sucesso):**
```json
{
    "ok": true,
    "message": "Email verificado! Sua internet foi renovada por 30 minutos.",
    "internet_expires_at": "2025-11-17T15:00:00Z",
    "internet_active": true
}
```

### 5. GET /api/v1/access/{id}/status
Retorna status atual do acesso

**Response:**
```json
{
    "access_id": "abc123def456",
    "internet_active": true,
    "internet_expires_at": "2025-11-17T14:30:00Z",
    "phone_verified": true,
    "email_verified": false,
    "time_remaining_seconds": 1200
}
```

---

## Fluxo de Notificacoes

### Quando Internet Expira

1. **Sistema detecta expiracao**
   - Timer no cliente chega a 0
   - Socket.io envia evento para servidor
   - Servidor marca status como expirado

2. **Notificacao enviada**
   - Browser notification API
   - Push notification (se suportado)
   - Mensagem SMS opcional

3. **Usuario clica na notificacao**
   - Redirecionado para `/renew?access_id=abc123`
   - Pagina de renovacao com email pre-preenchido
   - Formulario para enviar OTP

---

## Arquivos Frontend

### Estrutura simplificada
```
frontend/
├── index.html          # Portal inicial
├── register.html       # Formulario de cadastro
├── verify-phone.html   # Verificacao de telefone (OTP)
├── renew.html         # Renovacao de acesso
├── verify-email.html   # Verificacao de email (OTP)
├── success.html        # Tela de sucesso
├── css/
│   └── style.css       # Estilos globais
└── js/
    ├── app.js         # Logica principal
    ├── timer.js        # Gerenciador de timer
    └── notifications.js # Sistema de notificacoes
```

### Mudancas nos arquivos

**Removidas:**
- step1.html (substituida por register.html)
- step3.html (substituida por verify-email.html)
- step4.html (removida - foco em telefone e email)
- step5.html (substituida por success.html)

**Mantidas/Modificadas:**
- step2.html → verify-phone.html
- style.css (mantida com ajustes)
- app.js (reescrita com novo fluxo)

---

## Comportamento do Timer

### Cliente (JavaScript)
```javascript
// Iniciar timer de 30 minutos
const INTERNET_DURATION = 30 * 60 * 1000; // 30 minutos

setInterval(() => {
    timeRemaining--;
    
    // Atualizar display
    updateTimerDisplay(timeRemaining);
    
    // Se chegou a 0, notificar usuario
    if (timeRemaining <= 0) {
        notifyExpiration();
        showRenewButton();
    }
    
    // Se falta 5 minutos, avisar
    if (timeRemaining === 5 * 60) {
        showWarning('Sua internet expirara em 5 minutos');
    }
}, 1000);
```

### Servidor (Flask)
```python
@app.route('/api/v1/access/<access_id>/status')
def check_status(access_id):
    session = AccessSession.query.get(access_id)
    
    if session.internet_expires_at < datetime.now():
        # Internet expirou
        session.internet_active = False
        db.session.commit()
        return jsonify({
            'internet_active': False,
            'message': 'Sua internet expirou. Clique aqui para renovar.'
        }), 403
    
    return jsonify({
        'internet_active': True,
        'internet_expires_at': session.internet_expires_at.isoformat()
    })
```

---

## Resumo das Vantagens

✅ **Mais rapido**: Usuario consegue acesso em 2-3 minutos
✅ **Mais simples**: Apenas 2 etapas principais
✅ **Melhor UX**: Notificacoes claras sobre expiracao
✅ **Menos complexo**: Menos validacoes para gerenciar
✅ **CPF opcional**: Pode ser adicionado depois se necessario
✅ **Email como renovacao**: Garante email valido sem overhead inicial
