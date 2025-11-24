# Projeto Leads Artemys

## Descrição

Portal cativo para onboarding simplificado de leads com autenticação de 2 fases baseada em OTP (One-Time Password). O projeto implementa um fluxo de verificação de telefone e e-mail com gestão de sessão segura e conformidade LGPD.

## Arquitetura

### Visão Geral

O projeto utiliza um fluxo de 2 fases para converter visitantes em leads verificados:

- **Fase 1**: Registro + Verificação de Telefone via OTP (5 min)
- **Fase 2**: Renovação de Acesso + Verificação de E-mail via OTP (10 min)

### Stack Tecnológico

**Backend**:
- Python + Flask
- API RESTful em `/api/v1/access/`
- Gestão de OTP
- Banco de dados (PostgreSQL)

**Frontend**:
- HTML5 + CSS3
- JavaScript vanilla (ES6)
- Fetch API para comunicação com backend
- SessionStorage para gestão de estado

## Endpoints da API

### Fase 1: Registro e Verificação de Telefone

```bash
# Registrar novo lead
POST /api/v1/access/register
Body: {
  "full_name": "João Silva",
  "phone": "+55 11 99999-9999",
  "lgpd_consent": true
}

# Verificar OTP de telefone
POST /api/v1/access/verify-phone
Body: {
  "access_id": "abc123",
  "otp": "123456"
}
```

### Fase 2: Renovação e Verificação de E-mail

```bash
# Renovar acesso
POST /api/v1/access/renew
Body: {
  "token": "token_phase_2"
}

# Verificar OTP de e-mail
POST /api/v1/access/verify-email
Body: {
  "transaction_id": "789",
  "otp": "654321"
}
```

### Endpoint de Status

```bash
# Verificar status da sessão
GET /api/v1/access/{id}/status
```

### Health Check

```bash
# Verificar saúde da API
GET /api/v1/health
```

## Estrutura de Diretórios

```
projeto_leads_artemys/
├── app/
│   ├── api/v1/
│   │   ├── __init__.py
│   │   ├── access.py       # Endpoints de controle de acesso
│   │   ├── health.py       # Health checks
│   │   ├── __init__.py
│   ├┠── models/         # Modelos de dados
│   ├┠── services/       # Lógica de negócios
│   └── main.py         # Aplicação Flask
├── frontend/
│   ├── register.html           # Formulário de registro
│   ├── verify-phone.html       # Verificação de telefone
│   ├── renew.html              # Renovação de acesso
│   ├── verify-email.html       # Verificação de e-mail
│   ├── success.html            # Página de sucesso
│   ├── css/
│   │   └── style.css              # Estilos globais
│   ├┠── js/
│   │   ├── utils.js                # Utiliários compartilhados
│   │   ├── register.js             # Lógica de registro
│   │   ├── verify-phone.js         # Lógica de OTP telefone
│   │   ├── renew.js                # Lógica de renovação
│   │   ├── verify-email.js         # Lógica de OTP e-mail
│   └── success.js              # Lógica da página de sucesso
├── ONBOARDING_FLOW.md      # Documentação de fluxo
├── PHASE_4_COMPLETION.md   # Relatório de Fase 4
├── BACKEND_CONSOLIDATION_ANALYSIS.md  # Análise de consolidação
├── PHASE_4_5_6_ROADMAP.md  # Roadmap de fases
├── .env.example            # Exemplo de configuração
├── requirements.txt        # Dependências Python
└── README.md               # Este arquivo
```

## Instalação e Configuração

### Pré-requisitos

- Python 3.8+
- PostgreSQL 12+
- Node.js (opcional, para ferramentas de desenvolvimento)

### Setup Backend

```bash
# Clonar repositório
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas configurações

# Iniciar servidor
python app/main.py
```

### Acessar Frontend

```bash
# Abrir no navegador
http://localhost:5000/frontend/register.html
```

## Fluxo de Uso

1. **Página Inicial**: Acessar `register.html`
2. **Preencher Formulário**: Nome, telefone e consentimento LGPD
3. **Receber OTP**: Código enviado via SMS (5 min válido)
4. **Inserir OTP Telefone**: Validar código recebido
5. **Renovar Acesso**: Ir para `renew.html`
6. **Inserir OTP E-mail**: Validar código enviado por e-mail (10 min válido)
7. **Sucesso**: Ver página de sucesso com contagem regressiva de 30 min

## LGPD e Conformidade

- ✅ Consentimento explícito coletado no início
- ✅ Prova de consentimento armazenada (timestamp + IP)
- ✅ Todos os dados vinculados a consentimento válido
- ✅ Opção de revogação disponível
- ✅ Retenção de dados: 12 meses após cadastro
- ✅ Direito ao esquecimento: deletar dados se solicitado

## Melhorias Recentes (Fase 4-5)

- ✅ Simplificado de 4 fases para 2 fases
- ✅ Removido requisito de validação de CPF
- ✅ Consolidado de 20+ endpoints para 5 endpoints
- ✅ Frontend HTML obsoleto removido (7 arquivos)
- ✅ JavaScript modular criado e integrado
- ✅ Documentação atualizada para 2 fases
- ✅ Backend simplificado (apenas access.py + health.py)

## Testes

### Testar Endpoints da API

```bash
# Registrar novo lead
curl -X POST http://localhost:5000/api/v1/access/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "phone": "+55 11 99999-9999",
    "lgpd_consent": true
  }'

# Verificar status
curl http://localhost:5000/api/v1/access/{access_id}/status
```

### Testar Frontend

1. Abrir `http://localhost:5000/frontend/register.html`
2. Preencher formulário
3. Verificar console do navegador para erros
4. Acompanhar fluxo de OTP

## Documentação Adicional

- [DEPLOY_FINAL_CHECKLIST.md](./DEPLOY_FINAL_CHECKLIST.md) - Guia completo de deploy com checklist passo-a-passo
- [QUICK_START.md](./QUICK_START.md) - Guia TL;DR para deploy rápido em AWS

- [ONBOARDING_FLOW.md](./ONBOARDING_FLOW.md) - Fluxo completo de 2 fases
- [PHASE_4_COMPLETION.md](./PHASE_4_COMPLETION.md) - Relatório de conclusão
- [BACKEND_CONSOLIDATION_ANALYSIS.md](./BACKEND_CONSOLIDATION_ANALYSIS.md) - Análise backend
- [PHASE_4_5_6_ROADMAP.md](./PHASE_4_5_6_ROADMAP.md) - Roadmap de fases

## Contribuindo

1. Fazer fork do repositório
2. Criar branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## Licença

Este projeto está sob a licença MIT.

## Autor

**X-Gabe** - Desenvolvimento e manutenção

---

**Última atualização**: Fase 5 - Phase 5 Documentation Update
**Status**: ✅ Pronto para produção
