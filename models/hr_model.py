from models import fetch_records, insert_record, update_record


def _status_to_class(status):
    return (status or "").strip().lower().replace(" ", "-")


def _format_date(value):
    if value is None:
        return ""
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    return str(value)[:10]


def get_hr_dashboard_stats():
    """Return summary counts for the HR Manager dashboard."""
    rows = fetch_records(
        """
        SELECT
            (SELECT COUNT(*) FROM internships) AS total_internships,
            (SELECT COUNT(*) FROM internships WHERE status = 'Active') AS active_internships,
            (SELECT COUNT(*) FROM internship_applications WHERE status = 'Pending') AS pending_applications,
            (SELECT COUNT(*) FROM internship_applications WHERE status = 'Approved') AS approved_applications
        """
    )
    if not rows:
        return {
            "total_internships": 0,
            "active_internships": 0,
            "pending_applications": 0,
            "approved_applications": 0,
        }
    return rows[0]


def get_recent_internship_applications(limit=5):
    """Load the most recent internship applications joined with applicant and internship."""
    rows = fetch_records(
        """
        SELECT
            ia.id,
            u.name AS applicant_name,
            i.title AS internship_title,
            ia.application_date,
            ia.status
        FROM internship_applications ia
        INNER JOIN users u ON ia.applicant_id = u.id
        INNER JOIN internships i ON ia.internship_id = i.id
        ORDER BY ia.application_date DESC, ia.id DESC
        LIMIT :limit
        """,
        {"limit": limit},
    )
    formatted = []
    for row in rows:
        formatted.append(
            {
                "id": row["id"],
                "request_id": f"APP-{row['id']:03d}",
                "applicant_name": row["applicant_name"],
                "internship_title": row["internship_title"],
                "application_date": _format_date(row["application_date"]),
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
            }
        )
    return formatted


def can_approve_or_reject_request(status):
    """Return True when an application status allows Approve or Reject actions."""
    return status in ("Pending", "Under Review")


def get_all_application_requests():
    """Return all internship applications for the HR Application Requests table."""
    rows = fetch_records(
        """
        SELECT
            ia.id,
            u.name AS applicant_name,
            i.title AS internship_title,
            ia.application_date,
            ia.status
        FROM internship_applications ia
        INNER JOIN users u ON ia.applicant_id = u.id
        INNER JOIN internships i ON ia.internship_id = i.id
        ORDER BY ia.application_date DESC, ia.id DESC
        """
    )
    requests = []
    for row in rows:
        requests.append(
            {
                "id": row["id"],
                "request_id": f"APP-{row['id']:03d}",
                "applicant_name": row["applicant_name"],
                "internship_title": row["internship_title"],
                "application_date": _format_date(row["application_date"]),
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
                "can_decide": can_approve_or_reject_request(row["status"]),
            }
        )
    return requests


def _get_application_by_id(request_id):
    rows = fetch_records(
        """
        SELECT id, applicant_id, internship_id, application_date, status
        FROM internship_applications
        WHERE id = :request_id
        LIMIT 1
        """,
        {"request_id": request_id},
    )
    return rows[0] if rows else None


def approve_application_request(request_id):
    """Approve a Pending or Under Review application."""
    row = _get_application_by_id(request_id)
    if not row:
        return False, "not_found"
    if row["status"] == "Completed":
        return False, "completed"
    if not can_approve_or_reject_request(row["status"]):
        return False, "locked"

    update_record(
        "UPDATE internship_applications SET status = 'Approved' WHERE id = :request_id",
        {"request_id": request_id},
    )
    return True, "approved"


def reject_application_request(request_id):
    """Reject a Pending or Under Review application."""
    row = _get_application_by_id(request_id)
    if not row:
        return False, "not_found"
    if row["status"] == "Completed":
        return False, "completed"
    if not can_approve_or_reject_request(row["status"]):
        return False, "locked"

    update_record(
        "UPDATE internship_applications SET status = 'Rejected' WHERE id = :request_id",
        {"request_id": request_id},
    )
    return True, "rejected"


def get_approved_application_requests():
    """Return Approved internship applications ready for completion."""
    rows = fetch_records(
        """
        SELECT
            ia.id,
            u.name AS applicant_name,
            i.title AS internship_title,
            ia.application_date,
            ia.status
        FROM internship_applications ia
        INNER JOIN users u ON ia.applicant_id = u.id
        INNER JOIN internships i ON ia.internship_id = i.id
        WHERE ia.status = 'Approved'
        ORDER BY ia.application_date DESC, ia.id DESC
        """
    )
    requests = []
    for row in rows:
        requests.append(
            {
                "id": row["id"],
                "request_id": f"APP-{row['id']:03d}",
                "applicant_name": row["applicant_name"],
                "internship_title": row["internship_title"],
                "application_date": _format_date(row["application_date"]),
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
            }
        )
    return requests


def complete_internship_application(request_id):
    """Mark an Approved application as Completed and record completion history."""
    row = _get_application_by_id(request_id)
    if not row:
        return False, "not_found"
    if row["status"] == "Completed":
        return False, "completed"
    if row["status"] != "Approved":
        return False, "locked"

    update_record(
        "UPDATE internship_applications SET status = 'Completed' WHERE id = :request_id",
        {"request_id": request_id},
    )
    insert_record(
        """
        INSERT INTO internship_history (applicant_id, internship_id, completion_date, status)
        VALUES (:applicant_id, :internship_id, CURDATE(), 'Completed')
        """,
        {
            "applicant_id": row["applicant_id"],
            "internship_id": row["internship_id"],
        },
    )
    return True, "completed"
