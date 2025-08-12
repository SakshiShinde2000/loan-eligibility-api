from app import create_app
from app.config import DevConfig, ProdConfig, ENV

config = ProdConfig() if ENV == "prod" else DevConfig()

print("🔐 API KEY from ENV:", config.API_SECRET_KEY)

app = create_app()

if __name__ == '__main__':
    app.run(debug=config.DEBUG)
