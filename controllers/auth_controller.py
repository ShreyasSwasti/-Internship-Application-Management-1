
import re

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
)

from models.user_model import (
    authenticate_user,
    create_applicant,
    get_user_by_email,
)

auth_bp = Blueprint("auth", __name__)


def is_valid_email(email):
    """Validate the basic structure of an email address."""
    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return bool(re.fullmatch(email_pattern, email))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        qualification = (
            request.form.get("qualification") or ""
        ).strip()

        form_data = {
            "name": name,
            "email": email,
            "qualification": qualification,
        }

        # Validate required fields
        if not all([name, email, password, qualification]):
            flash("All fields are required.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        # Validate name
        if len(name) > 100:
            flash("Name cannot exceed 100 characters.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        # Validate email
        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        if len(email) > 254:
            flash("Email address is too long.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        # Validate password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        # Check for existing account
        if get_user_by_email(email):
            flash("This email is already registered.", "error")
            return render_template(
                "register.html", form_data=form_data
            )

        # Create applicant account
        create_applicant(
            name,
            email,
            password,
            qualification,
        )

        flash(
            "Registration successful. Please login to continue.",
            "success",
        )

        return redirect("/login")

    return render_template("register.html", form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html", email=email)

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return render_template("login.html", email=email)

        user = authenticate_user(email, password)

        if not user:
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email)

        # Start a fresh authenticated session
        session.clear()

        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["role"] = user["role"]

        # Redirect according to user role
        if user["role"] == "HR Manager":
            return redirect("/hr/dashboard")

        if user["role"] == "Applicant":
            return redirect("/applicant/dashboard")

        session.clear()
        flash("Your account has an invalid role.", "error")
        return redirect("/login")

    return render_template("login.html", email="")


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect("/login")
