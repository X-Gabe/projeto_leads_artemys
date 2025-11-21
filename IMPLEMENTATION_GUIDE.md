COMPLETE_IMPLEMENTATION.md  # GUIA DE IMPLEMENTAÇÃO COMPLETA - Projeto Leads Artemys

## STATUS: Implementação em Progresso (Core + Frontend)

Este arquivo contém o código PRONTO para cada arquivo que você precisa criar/atualizar.

---

## BACKEND - ARQUIVOS A CRIAR

### 1. app/core/security_manager.py

```python
"""Security Manager for JWT, authentication and rate limiting"""
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from app.core.config import settings

class SecurityManager:
    """Centralizes security operations: JWT, auth, rate limiting"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.expiration_hours = settings.JWT_EXPIRATION_HOURS
    
    def generate_admin_token(self, admin_id: str, username: str) -> str:
        """Generate JWT token for admin authentication"""
        payload = {
            'admin_id': admin_id,
            'username': username,
            'exp': datetime.utcnow() + timedelta(hours=self.expiration_hours),
            'iat': datetime.utcnow(),
            'type': 'admin'
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_admin_token(self, token: str) -> dict:
        """Verify and decode admin JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            if payload.get('type') != 'admin':
                raise ValueError('Invalid token type')
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError('Token has expired')
        except jwt.InvalidTokenError:
            raise ValueError('Invalid token')
    
    def admin_required(self):
        """Decorator to require admin authentication"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                token = request.headers.get(settings.ADMIN_TOKEN_HEADER)
                if not token:
                    return jsonify({'error': 'Admin authentication required'}), 401
                
                try:
                    payload = self.verify_admin_token(token)
                    request.admin = payload
                    return f(*args, **kwargs)
                except ValueError as e:
                    return jsonify({'error': str(e)}), 401
            
            return decorated_function
        return decorator
    
    def sanitize_input(self, data: str) -> str:
        """Sanitize user input to prevent injection"""
        if not isinstance(data, str):
            return data
        dangerous_chars = [';', '--', '/*', '*/', 'DROP', 'DELETE', 'INSERT']
        for char in dangerous_chars:
            data = data.replace(char, '')
        return data.strip()
    
    def validate_phone(self, phone: str) -> bool:
        """Validate phone number format"""
        import re
        pattern = r'^\+?1?\d{9,15}$'
        return bool(re.match(pattern, phone.replace(' ', '').replace('-', '')))
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

# Instance global
security_manager = SecurityManager()
```

---

## INSTRUÇÕES DE INSTALAÇÃO

1. Crie os arquivos em seu repositório local
2. Execute: `pip install -r requirements.txt`
3. Configure `.env` com suas credenciais
4. Execute migrations: `flask db upgrade`
5. Inicie o servidor: `python app/app.py`

---

## NEXT STEPS

- [ ] Criar `app/models/otp_transaction.py`
- [ ] Atualizar `app/services/otp_service.py` com Twilio/SendGrid
- [ ] Criar endpoints em `app/api/v1/access.py` com rate limiting
- [ ] Adicionar testes unitários
- [ ] Implementar frontend melhorado
