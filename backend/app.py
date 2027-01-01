from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from backend.config import Config
from backend.database import db
from backend.routes import auth_bp, farmer_bp, prediction_bp


def create_app():
    app = Flask(
        __name__,
        static_folder=str(Config.FRONTEND_DIR),
        static_url_path="",
    )
    app.config.from_object(Config)
    CORS(app, supports_credentials=True, origins=os_origins())
    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(prediction_bp)

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.errorhandler(413)
    def file_too_large(_error):
        return jsonify({"error": "Image must be 10 MB or smaller."}), 413

    with app.app_context():
        db.create_all()

    return app


def os_origins():
    import os

    return os.getenv("CORS_ORIGINS", "http://localhost:5000").split(",")


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
