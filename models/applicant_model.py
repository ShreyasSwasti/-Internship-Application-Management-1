from models import fetch_records, insert_record
from models.internship_model import get_internship_by_id, get_internship_records

ACTIVE_APPLICATION_STATUSES = ("Pending", "Under Review", "Approved")


def _status_to_class(status):
    return (status or "").strip().lower().replace(" ", "-")


def _format_date(value):
    if value is None:
        return ""
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    return str(value)[:10]


def get_applicant_dashboard_stats(user_id):
    """Return summary card counts for an applicant."""
    rows = fetch_records(
        """
        SELECT
            (SELECT COUNT(*) FROM internship_applications WHERE applicant_id = :user_id) AS total_applications,
            (SELECT COUNT(*) FROM internship_applications WHERE applicant_id = :user_id AND status = 'Approved') AS approved_applications,
            (SELECT COUNT(*) FROM internship_history WHERE applicant_id = :user_id AND status = 'Completed') AS completed_internships,
            (SELECT COUNT(*) FROM internship_applications WHERE applicant_id = :user_id AND status IN ('Pending', 'Under Review', 'Approved')) AS active_applications
        """,
        {"user_id": user_id},
    )
    if not rows:
        return {
            "total_applications": 0,
            "approved_applications": 0,
            "completed_internships": 0,
            "active_applications": 0,
        }
    return rows[0]


def get_current_internship_application_status(user_id):
    """Return Pending, Under Review, and Approved applications for the applicant dashboard."""
    rows = fetch_records(
        """
        SELECT
            ia.id,
            i.title AS internship_title,
            ia.application_date,
            ia.status
        FROM internship_applications ia
        INNER JOIN internships i ON ia.internship_id = i.id
        WHERE ia.applicant_id = :user_id
          AND ia.status IN ('Pending', 'Under Review', 'Approved')
        ORDER BY ia.application_date DESC, ia.id DESC
        """,
        {"user_id": user_id},
    )
    results = []
    for row in rows:
        results.append(
            {
                "id": row["id"],
                "internship_title": row["internship_title"],
                "application_date": _format_date(row["application_date"]),
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
            }
        )
    return results


def get_active_applied_internship_ids(user_id):
    """Return set of internship ids for which the applicant already has an active application."""
    rows = fetch_records(
        """
        SELECT DISTINCT internship_id
        FROM internship_applications
        WHERE applicant_id = :user_id
          AND status IN ('Pending', 'Under Review', 'Approved')
        """,
        {"user_id": user_id},
    )
    return {row["internship_id"] for row in rows}


def get_browse_internship_records(
    user_id, title_search="", department_filter="", duration_filter=""
):
    """Return filtered internships annotated with availability and whether the applicant applied."""
    internships = get_internship_records(title_search, department_filter, duration_filter)
    applied_ids = get_active_applied_internship_ids(user_id)

    for item in internships:
        is_active = item["status"] == "Active"
        has_openings = int(item["openings"]) > 0
        is_applied = item["id"] in applied_ids
        item["is_active"] = is_active
        item["is_applied"] = is_applied
        item["can_apply"] = is_active and has_openings and not is_applied

    return internships


def get_internships_for_apply_select(user_id):
    """Return Active internships with openings > 0 that the applicant has not actively applied to."""
    applied_ids = get_active_applied_internship_ids(user_id)
    rows = fetch_records(
        """
        SELECT id, title, department, duration, openings, status
        FROM internships
        WHERE status = 'Active' AND openings > 0
        ORDER BY title ASC
        """
    )
    return [row for row in rows if row["id"] not in applied_ids]


def validate_internship_application_form(user_id, internship_id, application_reason):
    """Validate applicant internship application submission."""
    errors = []
    clean_internship_id = (str(internship_id) if internship_id is not None else "").strip()
    clean_reason = (application_reason or "").strip()

    if not clean_internship_id:
        errors.append("Please select an internship.")
    if not clean_reason:
        errors.append("Application reason is required.")

    if clean_internship_id:
        if not clean_internship_id.isdigit():
            errors.append("Selected internship is not available.")
        else:
            iid = int(clean_internship_id)
            internship = get_internship_by_id(iid)
            if not internship or internship["status"] != "Active" or int(internship["openings"]) <= 0:
                errors.append("Selected internship is not available.")
            elif iid in get_active_applied_internship_ids(user_id):
                errors.append("You have already applied for this internship.")

    return errors


def insert_internship_application(user_id, internship_id, application_reason):
    """Insert a new Pending internship application with today's date."""
    return insert_record(
        """
        INSERT INTO internship_applications (
            applicant_id, internship_id, application_date, status, application_reason
        )
        VALUES (:applicant_id, :internship_id, CURDATE(), 'Pending', :application_reason)
        """,
        {
            "applicant_id": user_id,
            "internship_id": int(internship_id),
            "application_reason": application_reason.strip(),
        },
    )


def get_applicant_internship_applications(user_id):
    """Return all applications belonging to the signed-in applicant."""
    rows = fetch_records(
        """
        SELECT
            ia.id,
            i.title AS internship_title,
            ia.application_date,
            ia.status
        FROM internship_applications ia
        INNER JOIN internships i ON ia.internship_id = i.id
        WHERE ia.applicant_id = :user_id
        ORDER BY ia.application_date DESC, ia.id DESC
        """,
        {"user_id": user_id},
    )
    applications = []
    for row in rows:
        applications.append(
            {
                "id": row["id"],
                "internship_title": row["internship_title"],
                "application_date": _format_date(row["application_date"]),
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
            }
        )
    return applications
