from flask import Blueprint, flash, redirect, render_template, request, session

from models.user_model import authenticate_user, create_applicant, get_user_by_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        password = (request.form.get("password") or "").strip()
        qualification = (request.form.get("qualification") or "").strip()

        if not name or not email or not password or not qualification:
            flash("All fields are required.", "error")
            return render_template(
                "register.html",
                form_data={
                    "name": name,
                    "email": email,
                    "qualification": qualification,
                },
            )

        if "@" not in email:
            flash("Please enter a valid email address.", "error")
            return render_template(
                "register.html",
                form_data={
                    "name": name,
                    "email": email,
                    "qualification": qualification,
                },
            )

        if get_user_by_email(email):
            flash("Email already registered.", "error")
            return render_template(
                "register.html",
                form_data={
                    "name": name,
                    "email": email,
                    "qualification": qualification,
                },
            )

        create_applicant(name, email, password, qualification)
        flash("Registration successful. Please <strong>login</strong> to continue.", "success")
        return render_template("register.html", form_data={})

    return render_template("register.html", form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip()
        password = (request.form.get("password") or "").strip()

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html", email=email)

        user = authenticate_user(email, password)
        if not user:
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email)

        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["role"] = user["role"]

        if user["role"] == "HR Manager":
            return redirect("/hr/dashboard")
        return redirect("/applicant/dashboard")

    return render_template("login.html", email="")


@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.clear()
    session.modified = True
    return redirect("/login")
