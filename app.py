from flask import Flask, render_template

from config import MAX_CONTENT_LENGTH
from routes.upload import upload_bp
from routes.chat import chat_bp

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

app.register_blueprint(upload_bp)
app.register_blueprint(chat_bp)


@app.route("/")
def home():
    return render_template("chat.html")


if __name__ == "__main__":
    app.run(debug=True)