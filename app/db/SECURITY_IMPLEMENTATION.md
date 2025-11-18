# Implementação de Segurança - Artemys Leads

## Objetivo Estratégico

**Proteção máxima contra acessos ilícitos e atividades maliciosas através de coleta e análise abrangente de dados do usuário com conformidade LGPD.**

Este sistema implementa uma estratégia multinível de detecção, logging e escalação para proteger a plataforma contra:
- Acesso a conteúdo infantil ilícito (CSAM)
- Tráfico de drogas e medicamentos ilegais
- Tráfico de armas
- Tráfico de pessoas
- Fraude e phishing
- Distribuição de malware

## Arquitetura de Segurança

### 1. **Modelos de Dados** (`security_models.py`)

#### Tabelas MySQL:

**`user_access_logs`** - Registro completo de todos os acessos
- URL completa
- Domínio e caminho acessados
- IP (anonymizado primeiros 3 octets + hash SHA256 do IP completo)
- User-Agent (hash SHA256 + original para análise)
- Device fingerprint (identificador único do dispositivo)
- Geolocalização (país, cidade, coordenadas)
- Timestamps de acesso
- Risk score (0-100)
- Flagged como suspeito (SIM/NÃO)
- TTL de 90 dias (conformidade LGPD)
- Índices para performance: user_id, domain, risk_score, timestamps

**`security_incidents`** - Incidentes detectados
- Tipo de incidente
- Severidade (CRÍTICA, ALTA, MÉDIA, BAIXA)
- Método de detecção
- Confiança de detecção (0-100%)
- Regras que corresponderam
- Ações tomadas
- Escalação para admin
- TTL de 7 anos (proteção legal)

**`content_blacklist`** - Lista negra de domínios e keywords
- Tipo de entrada (domínio, keyword, padrão)
- Valor/padrão
- Categoria (abuso infantil, drogas, armas, etc)
- Nível de ameaça
- Status (ativo/inativo)

**`anomaly_detection`** - Detecção de padrões anormais
- Tipo de anomalia
- Comportamento baseline vs atual
- Percentual de desvio
- Score de anomalia
- Link a incidentes relacionados

### 2. **Detector de Conteúdo Ilícito** (`illicit_content_detector.py`)

Sistema de 4 camadas de análise:

**Camada 1: Análise de Domínio**
- Detecção de .onion (Tor)
- TLDs suspeitos (.tk, .ml, .ga)
- Padrões de nomes de dark markets

**Camada 2: Análise de Caminho**
- Padrões em URLs: /buy/, /drugs/, /weapons/, etc
- Parâmetros de query suspeitos
- Estruturas de API ilícitas

**Camada 3: Correspondência de Keywords**
- Palavras-chave de abuso infantil
- Termos de tráfico de drogas
- Vocabulário de tráfico de armas
- Termos de fraude

**Camada 4: Análise de Entropia**
- Detecção de nomes de domínio randomizados
- Ofuscação de URLs
- Padrões maliciosos comuns

Cada camada produz um score de 0-1, o máximo é usado como risk_score final.

### 3. **Gerenciador de Segurança** (`security_manager.py`)

**Orquestrador central** que integra tudo:

```python
security_manager = SecurityManager()

# Logging de acesso com detecção automática
access_log, was_flagged = security_manager.log_user_access(
    user_id=user_id,
    session_id=session_id,
    url=url,
    ip_address=ip,
    user_agent=ua,
    device_fingerprint=fingerprint
)

# Se foi flagged, cria SecurityIncident automaticamente
# Se risk_score >= 0.8, escala para admin
```

## Conformidade LGPD

### Anonymização
- **IPs**: Armazenados apenas primeiros 3 octets (ex: 192.168.1.0)
- **IP Completo**: Hash SHA256 para comparação sem armazenar
- **User-Agent**: Hash SHA256 do completo + original apenas para análise
- **Dados Pessoais**: Armazenados com TTL e arquivados no S3

### Retenção
- **Logs de Acesso**: 90 dias (LGPD padrão)
- **Incidentes de Segurança**: 7 anos (proteção legal)
- **Blacklist**: Permanente (necessário para operação)

### Direitos do Usuário
- Todos os dados podem ser exportados em formato legível
- Dados podem ser deletados após TTL
- Dados de acesso não flagged deletados automaticamente

## Fluxo de Detecção

```
1. Usuário acessa URL
   ↓
2. SecurityManager.log_user_access() chamado
   ↓
3. IllicitContentDetector analisa URL
   ├─ Domain check
   ├─ Path check
   ├─ Keyword match
   └─ Entropy check
   ↓
4. Risk score calculado (0-100)
   ↓
5. Se >= 60%:
   ├─ UserAccessLog criado com flag=SUSPICIOUS
   └─ SecurityIncident criado
       ├─ Se >= 80%: ESCALADO PARA ADMIN
       └─ SNS alert enviado
   ↓
6. Se <= 60%:
   └─ UserAccessLog criado normalmente
```

## Integração no Backend (Flask)

### Middleware
```python
from services.logging_middleware import setup_logging_middleware
from app.db.security_manager import SecurityManager

app = Flask(__name__)
security_mgr = SecurityManager()

# Middleware automático para logging
setup_logging_middleware(app, security_mgr)

# Cada requisição é automaticamente logada
```

### Uso Manual em Endpoints
```python
@app.route('/api/access')
def track_access():
    url = request.args.get('url')
    access_log, flagged = security_manager.log_user_access(
        user_id=current_user.id,
        session_id=session_id,
        url=url,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string,
        device_fingerprint=get_device_fp()
    )
    
    if flagged:
        return jsonify({"blocked": True, "reason": "Content blocked"}), 403
    return jsonify({"blocked": False}), 200
```

## Visualização de Dados

### Views MySQL

**`vw_recent_incidents`** - Últimas 24 horas
```sql
SELECT * FROM vw_recent_incidents ORDER BY detected_at DESC;
```

**`vw_high_risk_users`** - Usuários com atividade suspeita
```sql
SELECT * FROM vw_high_risk_users WHERE avg_risk_score > 0.6;
```

## Próximos Passos

1. **Implementar API REST de Admin**
   - GET /admin/incidents - lista incidentes
   - GET /admin/users/{id}/activity - atividade do usuário
   - PUT /admin/incidents/{id} - resolver incidente

2. **Configurar SNS/SES Alerts**
   - Alertas em tempo real para incidentes CRÍTICOS
   - Digest diário de alta atividade

3. **Integrar com S3 Archival**
   - Dados > 90 dias movidos para S3 Glacier
   - Indexados para compliance queries

4. **CloudWatch Dashboards**
   - Gráficos de risk scores
   - Tendências de incident types
   - User behavior patterns

## Segurança da Própria Ferramenta

- Todos os hashes são SHA256
- IPs sempre anonymizados primeiro
- Acesso ao SecurityManager controlado via ACL
- Logs de quem acessou quais incidents
- Auditoria completa de mudanças

---

**Versão**: 1.0  
**Data**: 2025-11-18  
**Responsável**: Segurança - Projeto Leads Artemys
