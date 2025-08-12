from flask import request, jsonify
from functools import wraps
import logging
from app.config import DevConfig, ProdConfig, ENV

config = ProdConfig() if ENV == "prod" else DevConfig()

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        client_key = request.headers.get("X-API-KEY")
        logging.info(f"🔐 Received API Key: {client_key}")

        if client_key != config.API_SECRET_KEY:
            logging.warning("⛔ Unauthorized access attempt")
            return jsonify({"error": "Unauthorized access"}), 401

        return f(*args, **kwargs)
    return decorated
