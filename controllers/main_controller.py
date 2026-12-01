from flask import Blueprint, redirect

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET"])
def index():
    return redirect("/login")
