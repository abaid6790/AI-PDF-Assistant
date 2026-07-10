from flask import Blueprint, render_template

from database.crud import get_recent_chats

home_bp = Blueprint(
    "home",
    __name__
)


@home_bp.route("/")
def home():

    chats = get_recent_chats()

    return render_template(
        "index.html",
        chats=chats
    )