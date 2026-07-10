import os
from routes.home import home_bp
from routes.upload import upload_bp
from routes.chat import chat_bp
from flask import Flask
from flask import Flask, render_template
from config import Config
from database.database import db
from routes.test import test_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    os.makedirs(
        app.config["UPLOAD_FOLDER"],
        exist_ok=True
    )

    os.makedirs(
        app.config["TEMP_FOLDER"],
        exist_ok=True
    )

    os.makedirs(
    app.config["EXTRACTED_TEXT_FOLDER"],
    exist_ok=True
    )
    os.makedirs(
    os.path.join(
        app.config["PROCESSED_DATA_FOLDER"],
        "chunks"
    ),
    exist_ok=True
    )
    os.makedirs(
        app.config["PROCESSED_DATA_FOLDER"],
        exist_ok=True
    )
    os.makedirs(
        app.config["EMBEDDINGS_FOLDER"],
        exist_ok=True
    )
    os.makedirs(
        app.config["INDEX_FOLDER"],
        exist_ok=True
    )
    db.init_app(app)

    with app.app_context():
        from database import models

        db.create_all()
    app.register_blueprint(home_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(test_bp)
    print("\n========== ROUTES ==========")
    for rule in app.url_map.iter_rules():
        print(rule)
    print("============================\n")
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)