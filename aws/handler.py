#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AWS Lambda Handler for Projeto Leads Artemys
Integrates Flask application with AWS Lambda via Mangum
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from mangum import Mangum
    from app.app import create_app
    
    # Create Flask app
    app = create_app()
    
    # Create Mangum handler for AWS Lambda
    handler = Mangum(app, lifespan="off")
    
except Exception as e:
    print(f"Error initializing Lambda handler: {str(e)}")
    raise
