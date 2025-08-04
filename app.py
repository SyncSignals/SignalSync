import os
import logging
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

# Set up logging for debugging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default-secret-key-for-development")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# In-memory storage for trade signals (MVP requirement)
trade_signals = []

# Import routes after app creation to avoid circular imports
from routes import *

# Note: For development, use the flask_app workflow or main.py
# For production, use the gunicorn workflow (Start application)
