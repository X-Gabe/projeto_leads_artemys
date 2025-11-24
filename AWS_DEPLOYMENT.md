# AWS Deployment Guide - Projeto Leads Artemys

## Overview
This guide configures the Flask application on AWS with:
- **Database**: RDS MySQL (Always Free tier compatible)
- **Application Server**: EC2 or Lightsail (t2.micro recommended)
- **Storage**: S3 for backups (optional)
- **Auto-user registration** on WhatsApp OTP verification

---

## 1. AWS RDS MySQL Setup

### Create RDS Instance
```bash
# 1. Go to AWS Console > RDS > Create Database
# 2. Select:
#    - Engine: MySQL 8.0.35 (Free Tier eligible)
#    - Instance Class: db.t3.micro
#    - Storage: 20 GB (Free Tier = 20GB free)
#    - Publicly accessible: Yes (for testing)
#
# 3. Security Group: Allow inbound on port 3306 from EC2 security group
```

### Connection Details Example
```
Endpoint: projeto-leads.c9akciq32.us-east-1.rds.amazonaws.com
Port: 3306
Database: artemys_db
Username: admin
Password: YourSecurePassword123!
```

---

## 2. EC2 Instance Setup

### Launch EC2 Instance
```bash
# Instance Type: t2.micro (Free Tier)
# AMI: Amazon Linux 2 or Ubuntu 22.04 LTS
# Storage: 30GB (Free Tier)
```

### Install Dependencies
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.11 python3-pip git mysql-client

# Install Python dependencies
pip install -r requirements.txt
```

---

## 3. Configure Application for AWS

### Create `.env.production`
```bash
# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_APP=app/main.py
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# AWS RDS MySQL
DATABASE_URL=mysql+pymysql://admin:YourPassword@projeto-leads.c9akciq32.us-east-1.rds.amazonaws.com:3306/artemys_db

# WhatsApp Configuration
IAXEI_WHATSAPP_AUTH_TOKEN=your_token_here
IAXEI_WHATSAPP_TEMPLATE_ID=your_template_id
IAXEI_WHATSAPP_PHONE_NUMBER=5511987654321

# Security
SECRET_KEY=your_secret_key_here_min_32_chars
```

### Update `app.py` to use environment variable
```python
import os
from os.path import join, dirname
from dotenv import load_dotenv

load_dotenv('.env.production')

class Settings:
    database_url = os.getenv('DATABASE_URL', 'sqlite:///projeto_leads.db')
    whatsapp_token = os.getenv('IAXEI_WHATSAPP_AUTH_TOKEN')
```

---

## 4. Deploy Application

### Clone and Setup
```bash
cd /home/ec2-user
git clone https://github.com/X-Gabe/projeto_leads_artemys.git
cd projeto_leads_artemys

# Copy production env
cp .env.example .env.production
# Edit with actual values
nano .env.production

# Install dependencies
pip install -r requirements.txt
```

### Initialize Database
```bash
python -c "from app import create_app; app = create_app(); print('✅ Database initialized!')"
```

### Run with Gunicorn (Production)
```bash
# Install Gunicorn
pip install gunicorn

# Run
gunicorn -w 4 -b 0.0.0.0:5000 app.main:app
```

### Setup Systemd Service (Auto-restart)
```bash
sudo cat > /etc/systemd/system/artemys.service << EOF
[Unit]
Description=Projeto Leads Artemys
After=network.target

[Service]
Type=notify
User=ec2-user
WorkingDirectory=/home/ec2-user/projeto_leads_artemys
Environment="PATH=/home/ec2-user/venv/bin"
ExecStart=/home/ec2-user/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app.main:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl start artemys
sudo systemctl enable artemys
```

---

## 5. Auto-User Registration Flow

### How it Works
1. User sends WhatsApp message to bot
2. OTP sent to phone via SMS/WhatsApp
3. User verifies OTP
4. **Auto-registration**: New user created in RDS with:
   - Phone number (username)
   - Email (if provided)
   - Verified phone timestamp
   - Created timestamp

### Code Integration
```python
from app.utils.user_auto_register import auto_register_on_otp_verify

# In your OTP verification endpoint
if verify_otp(phone, otp_code):
    user = auto_register_on_otp_verify(phone, email)
    # User now exists in database
    return {"status": "success", "user_id": user.id}
```

---

## 6. Security Best Practices

✅ **Do:**
- Use environment variables for secrets
- Enable RDS automated backups
- Use security groups to restrict access
- Enable HTTPS with ACM certificate
- Set up CloudWatch monitoring

❌ **Don't:**
- Store credentials in code
- Use public RDS endpoint in production
- Disable backups
- Use weak passwords

---

## 7. Monitoring & Logs

### View Application Logs
```bash
sudo journalctl -u artemys -f  # Follow logs
sudo journalctl -u artemys -n 100  # Last 100 lines
```

### CloudWatch Logs
```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
sudo rpm -U ./amazon-cloudwatch-agent.rpm
```

---

## 8. Troubleshooting

### Database Connection Error
```bash
# Test RDS connection
mysql -h projeto-leads.c9akciq32.us-east-1.rds.amazonaws.com -u admin -p

# Check security group rules
aws ec2 describe-security-groups --group-ids sg-xxxxx
```

### Application Not Starting
```bash
# Check logs
sudo systemctl status artemys
sudo journalctl -u artemys -e

# Test connection
python -c "from app import create_app; create_app()"
```

---

## 9. Scaling Recommendations

- **LoadBalancer**: Use ALB for multiple EC2 instances
- **AutoScaling**: Setup ASG with CloudWatch metrics
- **Caching**: Add ElastiCache (Redis) for sessions
- **CDN**: Use CloudFront for static files

---

**Created**: 2025-11-24  
**Last Updated**: 2025-11-24  
**Status**: Ready for testing
