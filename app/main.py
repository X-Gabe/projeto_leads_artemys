#!/usr/bin/env python
# Entry point for the application

from app.app import create_app
import os

if __name__ == "__main__":
    app = create_app()
    
    # Get configuration from environment
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    
    # Run the application
    app.run(host=host, port=port, debug=debug)
