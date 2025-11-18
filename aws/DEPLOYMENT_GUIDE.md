# Artemys Leads - Security Implementation Deployment Guide

## 📋 Resumo Geral

Implementação **COMPLETA** de um sistema de segurança empresarial para o Projeto Artemys Leads, com:
- ✅ Backend Flask com detecção de conteúdo ilícito
- ✅ 5 Lambda Functions AWS para processamento automático
- ✅ SNS para alertas em tempo real
- ✅ Admin Dashboard REST API
- ✅ Unit tests completos
- ✅ LGPD compliance (90 dias de retenção)

## 🚀 Fase 1: Backend Flask (COMPLETO)

### 1.1 Arquivos Criados
```
app/
├── db/
│   ├── security_models.py (194 linhas) - Modelos de dados
│   ├── illicit_content_detector.py (207 linhas) - 4 camadas de detecção
│   ├── security_manager.py (270+ linhas) - Orquestrador principal
│   └── audit_logger.py - Logging estruturado
├── api/v1/
│   └── admin.py (261 linhas) - 5 endpoints REST
├── app.py - Integração SecurityManager
└── services/
    └── logging_middleware.py - Middleware automático

tests/
└── test_security.py (189 linhas) - Testes abrangentes
```

### 1.2 Funcionalidades Backend

**Detecção de Conteúdo Ilícito (4 camadas)**
- Domínios conhecidos (.onion, darknet, etc)
- Caminhos suspeitos (/cp/, /csam/, /drugs/)
- Palavras-chave maliciosas (hashing de contexto)
- Entropia de URL (detecção de ofuscação)

**Admin API Endpoints**
- `GET /admin/incidents` - Consultar incidents com filtros
- `GET /admin/users/{id}/activity` - Histórico de acesso
- `GET /admin/users/high-risk` - Usuários de risco
- `PUT /admin/incidents/{id}/resolve` - Resolver incidents
- `GET /admin/security-report` - Relatório de segurança

**Database Schema (MySQL 8.0.43)**
- `user_access_logs` - 90 dias de logs
- `security_incidents` - 7 anos de incidents
- `content_blacklist` - Domínios/palavras bloqueadas
- `anomaly_detection` - Pontuação de anomalia por usuário

## 🌩️ Fase 2: AWS Infrastructure (95% PRONTO)

### 2.1 Lambda Functions (5 functions)

**1. ProcessSecurityIncidents** (process_security_incidents.py)
- Trigger: SNS
- Função: Processa eventos do SNS e insere no banco
- Logs: Rastreamento por usuário

**2. DetectAnomalies** (detect_anomalies.py)
- Trigger: CloudWatch Events (a cada 5 minutos)
- Função: Calcula score de anomalia
- Detecção: Volume alto, endpoints únicos, tentativas falhadas

**3. ArchiveAccessLogs** (archive_access_logs.py)
- Trigger: CloudWatch Events (diariamente 02:00 UTC)
- Função: Move logs > 90 dias para S3 (LGPD compliance)
- Compressão: gzip + KMS encryption

**4. SendAlerts** (send_alerts.py)
- Trigger: SNS
- Função: Envia email/SMS para admins
- Priorização: SMS apenas para severity=HIGH

**5. GenerateReports** (generate_reports.py)
- Trigger: CloudWatch Events (diariamente 08:00 UTC)
- Função: Relatório diário com estatísticas
- Métricas: Requests, incidents, anomalias, bloqueios

### 2.2 Serviços AWS Criados

✅ **SNS Topic** (artemys-leads-security-alerts)
- ARN: `arn:aws:sns:us-east-1:390844747698:artemys-leads-security-alerts`
- Status: Ativo e funcional

### 2.3 Próximos Passos (Manual no Console AWS)

#### CloudWatch Log Groups
```bash
# Criar log groups para cada Lambda
/aws/lambda/artemys-leads-process-incidents
/aws/lambda/artemys-leads-detect-anomalies
/aws/lambda/artemys-leads-archive-logs
/aws/lambda/artemys-leads-send-alerts
/aws/lambda/artemys-leads-generate-reports

# Retention: 30 dias
```

#### S3 Audit Bucket
```bash
# Criar bucket
aws s3 mb s3://artemys-leads-audit-storage --region us-east-1

# Habilitar versionamento
aws s3api put-bucket-versioning \
  --bucket artemys-leads-audit-storage \
  --versioning-configuration Status=Enabled

# Adicionar lifecycle policy (guardar por 7 anos)
aws s3api put-bucket-lifecycle-configuration \
  --bucket artemys-leads-audit-storage \
  --lifecycle-configuration file://lifecycle.json

# Habilitar KMS encryption
aws s3api put-bucket-encryption \
  --bucket artemys-leads-audit-storage \
  --server-side-encryption-configuration file://encryption.json
```

#### API Gateway
```bash
# Criar API
aws apigateway create-rest-api \
  --name artemys-leads-security-api \
  --description "Admin Security API"

# Integrar com Lambda
# Adicionar rate limiting (100 req/min por API key)
# Configurar CORS
```

#### CloudWatch Alarms
```bash
# Alto volume de incidents
aws cloudwatch put-metric-alarm \
  --alarm-name high-incidents \
  --threshold 100 \
  --metric-name IncidentCount

# Anomalia detectada
aws cloudwatch put-metric-alarm \
  --alarm-name anomaly-detected \
  --threshold 0.8 \
  --metric-name AnomalyScore
```

## 📊 Compliance & Security

**LGPD Compliance**
- ✅ IPs anonimizados (primeiros 3 octetos)
- ✅ User-Agent hasheado (SHA256)
- ✅ Retenção: 90 dias logs, 7 anos incidents
- ✅ Arquivamento automático em S3
- ✅ Criptografia KMS em repouso
- ✅ SSL/TLS em trânsito

**Detecção de Ameaças**
- Conteúdo infantil ilícito (CSAM)
- Marketplaces de drogas
- Distribuição de malware
- Fraude e golpes
- Anomalias comportamentais

## 🔧 Deployment Steps

### 1. Preparar Lambda Layers
```bash
cd aws/lambda
pip install -r requirements.txt -t ./python
zip -r layer.zip python/
aws lambda publish-layer-version \
  --layer-name artemys-leads-deps \
  --zip-file fileb://layer.zip \
  --compatible-runtimes python3.9
```

### 2. Deploy Lambda Functions
```bash
for func in process_security_incidents detect_anomalies archive_access_logs send_alerts generate_reports; do
  zip ${func}.zip ${func}.py
  aws lambda create-function \
    --function-name artemys-leads-${func} \
    --runtime python3.9 \
    --role arn:aws:iam::390844747698:role/lambda-execution \
    --handler ${func}.lambda_handler \
    --zip-file fileb://${func}.zip \
    --layers arn:aws:lambda:us-east-1:390844747698:layer:artemys-leads-deps:1
done
```

### 3. Configurar Triggers
```bash
# SNS -> ProcessSecurityIncidents & SendAlerts
aws lambda create-event-source-mapping \
  --event-source-arn arn:aws:sns:us-east-1:390844747698:artemys-leads-security-alerts \
  --function-name artemys-leads-process-security-incidents

# CloudWatch Events -> DetectAnomalies (5 min)
aws events put-rule --name artemys-anomaly-detector --schedule-expression 'rate(5 minutes)'
aws events put-targets --rule artemys-anomaly-detector \
  --targets "Id"="1","Arn"="arn:aws:lambda:us-east-1:390844747698:function:artemys-leads-detect-anomalies"
```

## 📈 Monitoramento

**CloudWatch Dashboards**
- Total de requisições (últimas 24h)
- Incidents abertos vs resolvidos
- Anomalias detectadas por hora
- Taxa de sucesso das Lambda functions
- Erros e exceções

**Alertas Automáticos**
- HIGH severity incident → SMS imediato
- MEDIUM severity incident → Email
- Falha em Lambda → PagerDuty
- Anomalia score > 0.85 → Escalar

## 📝 Arquivos de Configuração Necessários

**lifecycle.json** (S3 Archive Policy)
```json
{
  "Rules": [{
    "Id": "archive-old-logs",
    "Status": "Enabled",
    "Transitions": [{
      "Days": 90,
      "StorageClass": "GLACIER"
    }],
    "Expiration": {
      "Days": 2555
    }
  }]
}
```

**encryption.json** (KMS Encryption)
```json
{
  "Rules": [{
    "ApplyServerSideEncryptionByDefault": {
      "SSEAlgorithm": "aws:kms",
      "KMSMasterKeyID": "arn:aws:kms:us-east-1:390844747698:key/YOUR-KEY-ID"
    }
  }]
}
```

## 🎯 Próximas Etapas

1. **Hoje**: Execute os comandos de deployment
2. **Amanhã**: Teste com tráfego de staging
3. **2 dias**: Validar alertas e logs
4. **3 dias**: Deploy em produção
5. **Ongoing**: Monitorar dashboards

## ❓ Troubleshooting

**Lambda timeout**
- Aumentar timeout para 60s
- Verificar conexão RDS
- Revisar query performance

**SNS não dispara**
- Verificar IAM permissions
- Confirmar policy em SNS topic
- Checar routing no EventBridge

**S3 upload falha**
- Verificar bucket policy
- Confirmar KMS key access
- Revisar tamanho de arquivo

## 📞 Support

Para suporte: security@artemys-leads.com
