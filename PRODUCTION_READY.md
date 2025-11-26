# Production Ready - Checklist & Deployment Guide

> ✅ **Status**: Production-ready with Docker + GitHub Actions CI/CD
> **Last Updated**: November 25, 2025

## 📋 Pre-Deployment Checklist

### Environment & Secrets Setup
- [ ] Set GitHub Secrets:
  - `AWS_ACCESS_KEY_ID`
  - `AWS_SECRET_ACCESS_KEY`
  - `DATABASE_URL` (RDS endpoint)
  - `SECRET_KEY` (Flask session secret)
- [ ] Configure `.env` on production server
- [ ] Update RDS credentials in AWS Secrets Manager

### AWS Setup
- [ ] EC2 instance running (artemys-server, t3.micro)
- [ ] Security groups configured with inbound rules for port 5000, 80, 443
- [ ] RDS databases created (artemys-db, artemys-leads-db)
- [ ] S3 buckets verified for backups
- [ ] DynamoDB tables with PITR enabled
- [ ] RDS multi-AZ enabled for high availability

### Application
- [ ] Update `requirements.txt` with all dependencies
- [ ] Add `gunicorn` to requirements
- [ ] Test locally: `python app/main.py`
- [ ] Run tests: `pytest tests/ -v`
- [ ] Lint code: `flake8 app/`

### Docker
- [ ] Dockerfile builds successfully: `docker build -t artemys-leads:latest .`
- [ ] Container runs locally: `docker run -p 5000:5000 artemys-leads:latest`
- [ ] Health check passes: `curl http://localhost:5000/api/v1/health`

### CI/CD Pipeline
- [ ] GitHub Actions workflow (`.github/workflows/deploy.yml`) enabled
- [ ] Test job passes on commit
- [ ] Build job creates Docker image
- [ ] Deploy job configured for your EC2 endpoint

## 🚀 Deployment Steps

### Option 1: Manual Docker Deployment (Quick)

```bash
# SSH into EC2
ssh -i artemys-key.pem ec2-user@98.93.15.79

# Pull code from GitHub
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys

# Build Docker image
docker build -t artemys-leads:production .

# Run container
docker run -d \
  -p 5000:5000 \
  -e DATABASE_URL="postgresql://..." \
  -e SECRET_KEY="your-secret" \
  --restart unless-stopped \
  --name artemys-leads \
  artemys-leads:production

# Verify
curl http://localhost:5000/api/v1/health
```

### Option 2: GitHub Actions + AWS SSM (Automated)

1. Configure GitHub Secrets with AWS credentials
2. Update deploy job in `.github/workflows/deploy.yml` with EC2 details
3. Commit and push to `main` branch
4. GitHub Actions automatically:
   - Runs tests
   - Builds Docker image
   - Deploys to EC2

## 🔒 Production Security Checklist

- [ ] Use HTTPS with SSL/TLS certificate (Let's Encrypt)
- [ ] Enable API rate limiting
- [ ] Configure CORS properly
- [ ] Disable Flask debug mode
- [ ] Use environment variables for all secrets
- [ ] Enable CloudWatch alarms
- [ ] Configure CloudWatch Logs
- [ ] Enable VPC Flow Logs
- [ ] Set up WAF rules (AWS Web Application Firewall)
- [ ] Enable MFA for IAM users
- [ ] Rotate RDS certificates annually
- [ ] Enable RDS automated backups (30 days)
- [ ] Enable S3 versioning for backups
- [ ] Enable DynamoDB point-in-time recovery

## 📊 Monitoring & Observability

### CloudWatch Setup
```bash
# Create CloudWatch alarms for:
- EC2 CPU usage > 80%
- RDS database connections > 80
- API latency > 1000ms
- Error rate > 5%
```

### Logs
- Application logs: CloudWatch Logs
- Access logs: S3 bucket
- Error tracking: CloudWatch Error Logs

### Metrics
- Request count
- Error count
- Latency (p50, p95, p99)
- Database connections
- CPU/Memory usage

## 🔄 Maintenance & Updates

### Weekly
- Review CloudWatch alarms
- Check error logs
- Monitor database performance

### Monthly
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Rebuild Docker image
- Test disaster recovery procedures

### Quarterly
- Security audit
- Penetration testing
- Load testing
- Backup restoration test

## 🆘 Rollback Procedure

If something goes wrong after deployment:

```bash
# Stop current container
docker stop artemys-leads

# Rollback to previous image
docker run -d \
  -p 5000:5000 \
  -e DATABASE_URL="postgresql://..." \
  --restart unless-stopped \
  --name artemys-leads \
  artemys-leads:previous

# Verify
curl http://localhost:5000/api/v1/health
```

## 📞 Support & Troubleshooting

For issues:
1. Check CloudWatch Logs
2. Review container logs: `docker logs artemys-leads`
3. Verify database connectivity
4. Check security group rules
5. Review GitHub Actions workflow logs

## ✨ Next Steps for Full Production

1. **API Gateway**: Create Lambda function to expose via API Gateway
2. **Load Balancer**: Use ALB for horizontal scaling
3. **Auto Scaling**: Configure Auto Scaling Group for EC2
4. **CDN**: Add CloudFront for static assets
5. **Monitoring**: Set up DataDog/New Relic for advanced monitoring
6. **CI/CD**: Integrate Slack notifications
7. **Documentation**: Add API documentation (Swagger/OpenAPI)

---

**Deployment Status**: ✅ Ready for Production
**Last Deployment**: TBD
**Next Review**: 30 days
