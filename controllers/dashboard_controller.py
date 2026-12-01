from flask import Blueprint, render_template, session

from controllers.auth_helpers import applicant_required, hr_required
from models.applicant_model import (
    get_applicant_dashboard_stats,
    get_current_internship_application_status,
)
from models.hr_model import (
    get_hr_dashboard_stats,
    get_recent_internship_applications,
)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/hr/dashboard", methods=["GET"])
@hr_required
def hr_dashboard():
    stats = get_hr_dashboard_stats()
    recent_requests = get_recent_internship_applications(limit=5)
    return render_template(
        "hr_dashboard.html",
        stats=stats,
        recent_requests=recent_requests,
        active_nav="dashboard",
    )


@dashboard_bp.route("/applicant/dashboard", methods=["GET"])
@applicant_required
def applicant_dashboard():
    user_id = session.get("user_id")
    user_name = session.get("user_name", "")
    stats = get_applicant_dashboard_stats(user_id)
    current_applications = get_current_internship_application_status(user_id)
    return render_template(
        "applicant_dashboard.html",
        user_name=user_name,
        stats=stats,
        current_applications=current_applications,
        active_nav="dashboard",
    )
