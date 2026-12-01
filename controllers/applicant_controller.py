from flask import Blueprint, flash, redirect, render_template, request, session

from controllers.auth_helpers import applicant_required
from models.applicant_model import (
    get_applicant_internship_applications,
    get_browse_internship_records,
    get_internships_for_apply_select,
    insert_internship_application,
    validate_internship_application_form,
)
from models.history_model import (
    HISTORY_STATUS_OPTIONS,
    get_applicant_internship_history,
)
from models.internship_model import (
    get_department_filter_options,
    get_duration_filter_options,
)

applicant_bp = Blueprint("applicant", __name__)


@applicant_bp.route("/applicant/internships", methods=["GET"])
@applicant_required
def applicant_internships():
    user_id = session.get("user_id")
    title_search = (request.args.get("search_internship_title") or "").strip()
    department_filter = (request.args.get("department") or "").strip()
    duration_filter = (request.args.get("duration") or "").strip()

    internships = get_browse_internship_records(
        user_id=user_id,
        title_search=title_search,
        department_filter=department_filter,
        duration_filter=duration_filter,
    )
    department_options = get_department_filter_options()
    duration_options = get_duration_filter_options()

    return render_template(
        "applicant_internships.html",
        internships=internships,
        department_options=department_options,
        duration_options=duration_options,
        search_internship_title=title_search,
        selected_department=department_filter or "All Departments",
        selected_duration=duration_filter or "All Durations",
        active_nav="internships",
    )


@applicant_bp.route("/applicant/internships/apply", methods=["GET", "POST"])
@applicant_required
def applicant_apply():
    user_id = session.get("user_id")
    available_internships = get_internships_for_apply_select(user_id)

    if request.method == "POST":
        internship_id = (request.form.get("internship_id") or "").strip()
        application_reason = request.form.get("application_reason") or ""

        errors = validate_internship_application_form(
            user_id, internship_id, application_reason
        )
        if errors:
            for err in errors:
                flash(err, "error")
            return render_template(
                "applicant_application_form.html",
                available_internships=available_internships,
                selected_internship_id=internship_id,
                application_reason=application_reason,
                active_nav="internships",
            )

        insert_internship_application(user_id, internship_id, application_reason)
        flash("Internship application submitted successfully.", "success")
        return redirect("/applicant/applications")

    preselected_id = (request.args.get("internship_id") or "").strip()
    return render_template(
        "applicant_application_form.html",
        available_internships=available_internships,
        selected_internship_id=preselected_id,
        application_reason="",
        active_nav="internships",
    )


@applicant_bp.route("/applicant/applications", methods=["GET"])
@applicant_required
def applicant_applications():
    user_id = session.get("user_id")
    applications = get_applicant_internship_applications(user_id)
    return render_template(
        "applicant_applications.html",
        applications=applications,
        active_nav="applications",
    )


@applicant_bp.route("/applicant/history", methods=["GET"])
@applicant_required
def applicant_history():
    user_id = session.get("user_id")
    date_filter = (request.args.get("date") or "").strip()
    status_filter = (request.args.get("status") or "all").strip()
    history_records = get_applicant_internship_history(
        user_id=user_id,
        date_filter=date_filter,
        status_filter=status_filter,
    )
    return render_template(
        "applicant_history.html",
        history_records=history_records,
        status_options=HISTORY_STATUS_OPTIONS,
        selected_date=date_filter,
        selected_status=status_filter or "all",
        active_nav="history",
    )
