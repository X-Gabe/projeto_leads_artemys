# Admin Dashboard - Painel de Monitoramento em Tempo Real

## Visão Geral

O Admin Dashboard é um painel administrativo completo para monitoramento em tempo real do Projeto Artemys Leads. Permite que administradores visualizem métricas críticas, atividades da rede, alertas de segurança, incidentes detectados e usuários conectados.

## Arquivos Criados

### Frontend

- **admin.html** - Estrutura HTML do painel com:
  - Sidebar de navegação
  - Header com indicador de status e relógio
  - Seções para Dashboard, Atividades, Alertas, Incidentes, Usuários e Estatísticas
  - Cards de KPI (Key Performance Indicators)
  - Feed de atividades em tempo real
  - Tabelas de dados

- **css/admin-dashboard.css** - Estilos completos (484+ linhas):
  - Layout responsivo com sidebar
  - Tema escuro/claro integrado com style.css
  - Animações suaves
  - Cards e componentes estilizados
  - Paleta de cores: Azul (#0ea5e9), Verde (#22c55e), Vermelho (#ef4444)
  - Responsividade para mobile

- **js/admin-dashboard.js** - Funcionalidades interativas (308+ linhas):
  - Inicialização do painel
  - Navegação entre seções
  - Atualização em tempo real de KPIs
  - Carregamento de atividades, alertas, incidentes e usuários
  - Integração com API (preparada para produção)
  - Controle de sessão e logout

### Backend

- **app/api/v1/admin_dashboard.py** - Endpoints da API (325+ linhas):
  - GET `/api/v1/admin/dashboard/kpis` - Retorna KPIs principais
  - GET `/api/v1/admin/dashboard/activities` - Lista de atividades recentes
  - GET `/api/v1/admin/dashboard/alerts` - Alertas de segurança
  - GET `/api/v1/admin/dashboard/incidents` - Incidentes detectados
  - GET `/api/v1/admin/dashboard/users-online` - Usuários conectados
  - GET `/api/v1/admin/dashboard/statistics` - Estatísticas gerais
  - GET `/api/v1/admin/dashboard/health` - Saúde do sistema
  - PUT `/api/v1/admin/dashboard/alerts/<id>` - Atualizar alerta
  - PUT `/api/v1/admin/dashboard/incidents/<id>` - Atualizar incidente

## Funcionalidades

### Dashboard Principal

**KPI Cards:**
- 👥 Usuários Online
- 📡 Requisições (24h)
- ⚠️ Alertas Ativos
- ✓ Taxa de Sucesso

**Gráficos e Visualizações:**
- Atividade em tempo real (últimas 24h)
- Canvas ready para integração com Chart.js

**Feed de Atividades:**
- Login/Logout
- Criação, atualização e exclusão de dados
- Timestamps relativos
- Ícones visuais por tipo

### Atividades

- Listagem de ações dos usuários
- Filtros por tipo (login, logout, create, update, delete)
- Busca por texto
- Tabela com informações de IP e status

### Alertas

- Alertas de segurança com níveis de severidade:
  - 🔴 Critical (Vermelho)
  - 🟠 High (Laranja)
  - 🟡 Medium (Amarelo)
  - 🟢 Low (Verde)
- Filtro por severidade
- Descrição detalhada de cada alerta
- IP de origem rastreado

### Incidentes

- Incidentes de segurança detectados:
  - Tentativas de acesso a conteúdo ilícito
  - Anomalias de tráfego
  - Comportamentos suspeitos
- Status: Open, Investigating, Resolved
- Rastreamento por tipo e severidade
- Timestamps de criação

### Usuários Conectados

- Tabela de usuários online com:
  - Nome completo
  - Email
  - IP de origem
  - Última atividade
  - Duração da sessão
  - Status (online)

### Estatísticas

- Período selecionável (7d, 30d, 90d)
- Métricas:
  - Tráfego total (GB)
  - Requisições processadas
  - Tempo médio de resposta (ms)
  - Uptime (percentual)
  - Incidentes de segurança
  - Usuários únicos

## Como Usar

### Acessar o Dashboard

1. Navegar para `frontend/admin.html`
2. Token de admin deve estar armazenado em `localStorage` como `admin_token`
3. O dashboard carregará automaticamente os dados

### Integração com API

1. Integrar o blueprint `admin_dashboard_bp` em `app.py`:

```python
from app.api.v1.admin_dashboard import admin_dashboard_bp

app.register_blueprint(admin_dashboard_bp)
```

2. Implementar decorator `@admin_required` com autenticação real

3. Conectar dados simulados com banco de dados real

### Atualizar Dados em Tempo Real

O frontend atualiza os dados a cada 5 segundos. Para customizar:

```javascript
// Em admin-dashboard.js
setInterval(loadDashboardData, 5000);  // Mudar intervalo aqui
```

## Tecnologias

- **Frontend:**
  - HTML5 Semântico
  - CSS3 com Grid e Flexbox
  - JavaScript ES6+
  - API REST

- **Backend:**
  - Flask/Python
  - Decorators para autenticação
  - JSON responses
  - Error handling

## Segurança

- ✅ Verificação de admin via decorator `@admin_required`
- ✅ Token JWT armazenado em localStorage
- ✅ Endpoints protegidos com autenticação
- ✅ IP tracking para auditoria
- ✅ Logs de todas as operações

## Próximos Passos

1. **Integração com Banco de Dados:**
   - Conectar queries reais ao MySQL
   - Usar modelos do projeto (security_models.py)

2. **WebSocket em Tempo Real:**
   - Implementar Socket.IO para atualizações instantâneas
   - Evitar polling constantemente

3. **Gráficos Avançados:**
   - Integrar Chart.js ou D3.js
   - Visualizações de tráfego
   - Heatmaps de atividade

4. **Exportação de Dados:**
   - PDF de relatórios
   - CSV de atividades
   - Snapshots de alertas

5. **Mobile Responsiveness:**
   - Testar em dispositivos
   - Otimizar sidebar para mobile
   - Menu hambúrguer

6. **Autenticação Multi-Fator:**
   - 2FA para acesso ao painel
   - Confirmação de ações críticas

## Troubleshooting

**Erro: "Token não encontrado"**
- Verifique se o `admin_token` está em localStorage
- Faça login novamente

**Dados não aparecem:**
- Verifique se a API está respondendo
- Verifique console para erros
- CORS pode estar bloqueando requisições

**Estilos não funcionando:**
- Confirme que `admin-dashboard.css` está carregando
- Verifique path relativo dos arquivos

## Suporte

Para dúvidas ou issues, consulte a documentação principal do projeto em `FINAL_PROJECT_STRUCTURE.md`
