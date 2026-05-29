from flask import Flask
from flask_cors import CORS
from app.routes import api_bp
import os

def create_app(test_config=None):
    app = Flask(__name__)
    CORS(app)
    
    if test_config:
        app.config.update(test_config)
        
    # Register API blueprint
    app.register_blueprint(api_bp)
    
    # Ensure data directory exists
    os.makedirs(os.path.join(app.root_path, 'data'), exist_ok=True)
    
    return app
