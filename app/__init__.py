from flask import Flask
from app.config import DevConfig, ProdConfig, ENV
from app.db import init_db

def create_app():
    app = Flask(__name__)

    if ENV == "prod":
        app.config.from_object(ProdConfig)
    else:
        app.config.from_object(DevConfig)

    init_db()

    from app.main import main
    from app.main import routes
    app.register_blueprint(main)

    return app
