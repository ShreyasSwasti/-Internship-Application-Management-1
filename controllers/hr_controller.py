from flask import Blueprint, flash, redirect, render_template, request

from controllers.auth_helpers import hr_required
from models.history_model import HISTORY_STATUS_OPTIONS, get_hr_internship_history
from models.hr_model import (
    approve_application_request,
    complete_internship_application,
    get_all_application_requests,
    get_approved_application_requests,
    reject_application_request,
)
from models.internship_model import (
    delete_internship,
    get_department_filter_options,
    get_duration_filter_options,
    get_internship_by_id,
    get_internship_records,
    insert_internship_record,
    update_internship_record,
    validate_internship_form,
)

hr_bp = Blueprint("hr", __name__)


@hr_bp.route("/hr/internships", methods=["GET"])
@hr_required
def hr_internships():
    title_search = (request.args.get("search_internship_title") or "").strip()
    department_filter = (request.args.get("department") or "").strip()
    duration_filter = (request.args.get("duration") or "").strip()

    internships = get_internship_records(
        title_search=title_search,
        department_filter=department_filter,
        duration_filter=duration_filter,
    )
    department_options = get_department_filter_options()
    duration_options = get_duration_filter_options()

    return render_template(
        "hr_internships.html",
        internships=internships,
        department_options=department_options,
        duration_options=duration_options,
        search_internship_title=title_search,
        selected_department=department_filter or "All Departments",
        selected_duration=duration_filter or "All Durations",
        active_nav="internships",
    )


@hr_bp.route("/hr/internships/add", methods=["GET", "POST"])
@hr_required
def hr_add_internship():
    if request.method == "POST":
        title = request.form.get("title") or ""
        department = request.form.get("department") or ""
        duration = request.form.get("duration") or ""
        openings = request.form.get("openings") or ""
        status = request.form.get("status") or ""

        errors = validate_internship_form(title, department, duration, openings, status)
        if errors:
            for err in errors:
                flash(err, "error")
            return render_template(
                "hr_add_internship.html",
                form_data={
                    "title": title,
                    "department": department,
                    "duration": duration,
                    "openings": openings,
                    "status": status,
                },
                active_nav="internships",
            )

        insert_internship_record(title, department, duration, openings, status)
        flash("Internship added successfully.", "success")
        return redirect("/hr/internships")

    return render_template(
        "hr_add_internship.html",
        form_data={"title": "", "department": "", "duration": "", "openings": "", "status": ""},
        active_nav="internships",
    )


@hr_bp.route("/hr/internships/<int:internship_id>/edit", methods=["GET", "POST"])
@hr_required
def hr_edit_internship(internship_id):
    internship = get_internship_by_id(internship_id)
    if not internship:
        flash("Internship not found.", "error")
        return redirect("/hr/internships")

    if request.method == "POST":
        title = request.form.get("title") or ""
        department = request.form.get("department") or ""
        duration = request.form.get("duration") or ""
        openings = request.form.get("openings") or ""
        status = request.form.get("status") or ""

        errors = validate_internship_form(title, department, duration, openings, status)
        if errors:
            for err in errors:
                flash(err, "error")
            return render_template(
                "hr_edit_internship.html",
                internship={
                    "id": internship_id,
                    "title": title,
                    "department": department,
                    "duration": duration,
                    "openings": openings,
                    "status": status,
                },
                active_nav="internships",
            )

        update_internship_record(internship_id, title, department, duration, openings, status)
        flash("Internship updated successfully.", "success")
        return redirect("/hr/internships")

    return render_template(
        "hr_edit_internship.html",
        internship=internship,
        active_nav="internships",
    )


@hr_bp.route("/hr/internships/<int:internship_id>/delete", methods=["POST"])
@hr_required
def hr_delete_internship(internship_id):
    internship = get_internship_by_id(internship_id)
    if not internship:
        flash("Internship not found.", "error")
        return redirect("/hr/internships")

    success, reason = delete_internship(internship_id)
    if not success and reason == "blocked":
        flash(
            "Cannot delete internship with active applications. Set status to Inactive instead.",
            "error",
        )
        return redirect("/hr/internships")

    flash("Internship deleted successfully.", "success")
    return redirect("/hr/internships")


@hr_bp.route("/hr/application-requests", methods=["GET"])
@hr_required
def hr_application_requests():
    requests_list = get_all_application_requests()
    return render_template(
        "hr_application_requests.html",
        requests_list=requests_list,
        active_nav="application_requests",
    )


@hr_bp.route("/hr/application-requests/<int:request_id>/approve", methods=["POST"])
@hr_required
def hr_approve_request(request_id):
    success, status_key = approve_application_request(request_id)
    if success:
        flash("Internship application approved.", "success")
    elif status_key == "completed":
        flash("Completed internship applications cannot be modified.", "error")
    elif status_key == "not_found":
        flash("Internship application not found.", "error")
    else:
        flash("This internship application can no longer be modified.", "error")
    return redirect("/hr/application-requests")


@hr_bp.route("/hr/application-requests/<int:request_id>/reject", methods=["POST"])
@hr_required
def hr_reject_request(request_id):
    success, status_key = reject_application_request(request_id)
    if success:
        flash("Internship application rejected.", "success")
    elif status_key == "completed":
        flash("Completed internship applications cannot be modified.", "error")
    elif status_key == "not_found":
        flash("Internship application not found.", "error")
    else:
        flash("This internship application can no longer be modified.", "error")
    return redirect("/hr/application-requests")


@hr_bp.route("/hr/internship-processing", methods=["GET"])
@hr_required
def hr_internship_processing():
    approved_requests = get_approved_application_requests()
    return render_template(
        "hr_internship_processing.html",
        approved_requests=approved_requests,
        active_nav="internship_processing",
    )


@hr_bp.route("/hr/internship-processing/<int:request_id>/complete", methods=["POST"])
@hr_required
def hr_complete_internship(request_id):
    success, status_key = complete_internship_application(request_id)
    if success:
        flash("Internship completed successfully.", "success")
    elif status_key == "completed":
        flash("Completed internship applications cannot be modified.", "error")
    elif status_key == "not_found":
        flash("Internship application not found.", "error")
    else:
        flash("This internship application can no longer be modified.", "error")
    return redirect("/hr/internship-processing")


@hr_bp.route("/hr/history", methods=["GET"])
@hr_required
def hr_history():
    date_filter = (request.args.get("date") or "").strip()
    status_filter = (request.args.get("status") or "all").strip()
    history_records = get_hr_internship_history(
        date_filter=date_filter,
        status_filter=status_filter,
    )
    return render_template(
        "hr_history.html",
        history_records=history_records,
        status_options=HISTORY_STATUS_OPTIONS,
        selected_date=date_filter,
        selected_status=status_filter or "all",
        active_nav="history",
    )
