from functools import wraps
from flask import redirect, session


def is_logged_in():
    """Return True when a user_id exists in the session."""
    return bool(session.get("user_id"))


def is_hr_manager():
    """Return True when the signed-in user has the HR Manager role."""
    return session.get("role") == "HR Manager"


def is_applicant():
    """Return True when the signed-in user has the Applicant role."""
    return session.get("role") == "Applicant"


def hr_required(view_func):
    """Restrict route access to authenticated HR Manager users."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_hr_manager():
            return redirect("/applicant/dashboard")
        return view_func(*args, **kwargs)

    return wrapped


def applicant_required(view_func):
    """Restrict route access to authenticated Applicant users."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_applicant():
            return redirect("/hr/dashboard")
        return view_func(*args, **kwargs)

    return wrapped
