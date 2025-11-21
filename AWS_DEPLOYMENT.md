# AWS Deployment Guide - Projeto Leads Artemys

## Overview
This document provides step-by-step instructions for deploying the Projeto Leads Artemys application to AWS infrastructure using EC2, RDS, and optional CloudFront.

## Prerequisites
- AWS Account with appropriate permissions
- AWS CLI installed and configured
- Key pair created in AWS EC2
- Domain name (optional but recommended)
- SSL Certificate (can use AWS Certificate Manager - free)

## Architecture
- **Frontend**: CloudFront CDN + S3 (or served from EC2)
- **Backend**: EC2 Instance (t3.small or larger)
- **Database**: RDS MySQL 8.0
- **Storage**: S3 for user uploads
- **DNS**: Route 53 (optional)
- **Email/SMS**: External services (Twilio, SendGrid)

## Step 1: Create RDS MySQL Database

### 1.1 Launch RDS Instance
```bash
aws rds create-db-instance \
  --db-instance-identifier artemys-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --master-username admin \
  --master-user-password YOUR_SECURE_PASSWORD \
  --allocated-storage 20 \
  --storage-type gp2 \
  --publicly-accessible false \
  --multi-az false \
  --backup-retention-period 7
```

### 1.2 Security Group Configuration
- Allow inbound traffic on port 3306 from EC2 security group only
- Restrict outbound to necessary destinations

## Step 2: EC2 Instance Setup

### 2.1 Launch EC2 Instance
- **AMI**: Ubuntu 22.04 LTS
- **Instance Type**: t3.small (minimum)
- **Storage**: 30GB gp2
- **Security Group**: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS)
- **IAM Role**: Attach policy for S3 access

### 2.2 Connect to Instance
```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

### 2.3 Install Dependencies
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y mysql-client
sudo apt install -y nginx
sudo apt install -y supervisor
```

## Step 3: Application Deployment

### 3.1 Clone Repository
```bash
cd /home/ubuntu
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys
```

### 3.2 Setup Python Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3.3 Configure Environment
```bash
cp .env.example .env
# Edit .env with production values
nano .env
```

### 3.4 Database Setup
```bash
mysql -h your-rds-endpoint -u admin -p artemys < squemas.sql
```

## Step 4: Nginx Configuration

Create `/etc/nginx/sites-available/artemys`:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/ubuntu/projeto_leads_artemys/frontend/;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/artemys /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 5: SSL Certificate (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Step 6: Supervisor Configuration

Create `/etc/supervisor/conf.d/artemys.conf`:
```ini
[program:artemys]
command=/home/ubuntu/projeto_leads_artemys/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app.app:app
directory=/home/ubuntu/projeto_leads_artemys
user=ubuntu
autostart=true
autorestart=true
stderr_logfile=/var/log/artemys/error.log
stdout_logfile=/var/log/artemys/output.log
```

Start supervisor:
```bash
sudo systemctl restart supervisor
```

## Step 7: Monitoring & Logs

```bash
# Check application logs
tail -f /var/log/artemys/error.log

# Monitor supervisor
sudo supervisorctl status

# Check nginx
sudo tail -f /var/log/nginx/error.log
```

## Maintenance
- Regular database backups via RDS automated backups
- Monitor CloudWatch metrics
- Update security groups as needed
- Keep OS and dependencies updated

## Production Checklist
- [ ] Database backup configured
- [ ] SSL certificate installed
- [ ] Environment variables secured
- [ ] Logging configured and monitored
- [ ] Security groups properly configured
- [ ] Database encrypted
- [ ] Auto-scaling enabled (optional)
- [ ] Health checks configured
