from flask import Flask


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "change-this-to-a-random-secret"

    from app.routes import main
    app.register_blueprint(main)

    return app