
from models import fetch_records


HISTORY_STATUS_OPTIONS = [
    ("all", "All Status"),
    ("Pending", "Pending"),
    ("Under Review", "Under Review"),
    ("Approved", "Approved"),
    ("Rejected", "Rejected"),
    ("Completed", "Completed"),
]


def _status_to_class(status):
    """Convert application status into a CSS-friendly class name."""
    return (status or "").strip().lower().replace(" ", "-")


def _format_date(value):
    """Format date values consistently."""
    if value is None:
        return ""

    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")

    return str(value)[:10]


def _query_history(user_id=None, date_filter="", status_filter="all"):
    """Fetch internship application history with optional filters."""

    conditions = []
    params = {}

    # Filter applications by applicant ID
    if user_id is not None:
        conditions.append("ia.applicant_id = :user_id")
        params["user_id"] = user_id

    # Filter applications by application date
    clean_date = (date_filter or "").strip()

    if clean_date:
        conditions.append("DATE(ia.application_date) = :date_filter")
        params["date_filter"] = clean_date

    # Filter applications by status
    clean_status = (status_filter or "").strip()

    if clean_status and clean_status.lower() not in ("all", "all status"):
        conditions.append("LOWER(ia.status) = LOWER(:status_filter)")
        params["status_filter"] = clean_status

    # Build WHERE clause dynamically
    where_sql = (
        "WHERE " + " AND ".join(conditions)
        if conditions
        else ""
    )

    query = f"""
        SELECT
            ia.id,
            u.name AS applicant_name,
            i.title AS internship_title,
            ia.application_date,
            ia.status,

            (
                SELECT MAX(ih.completion_date)
                FROM internship_history ih
                WHERE ih.applicant_id = ia.applicant_id
                AND ih.internship_id = ia.internship_id
                AND ih.status = 'Completed'
            ) AS completion_date

        FROM internship_applications ia

        INNER JOIN users u
            ON ia.applicant_id = u.id

        INNER JOIN internships i
            ON ia.internship_id = i.id

        {where_sql}

        ORDER BY
            ia.application_date DESC,
            ia.id DESC
    """

    rows = fetch_records(query, params)

    records = []

    for row in rows:
        status = row["status"] or ""
        completion_date = row["completion_date"]

        is_completed = status.strip().lower() == "completed"

        records.append({
            "id": row["id"],
            "applicant_name": row["applicant_name"],
            "internship_title": row["internship_title"],

            "application_date": row["application_date"],
            "application_date_display": _format_date(
                row["application_date"]
            ),

            "completion_date": completion_date,
            "completion_date_display": (
                _format_date(completion_date)
                if is_completed and completion_date
                else "—"
            ),

            "status": status,
            "status_class": _status_to_class(status),
        })

    return records


def get_hr_internship_history(date_filter="", status_filter="all"):
    """
    Retrieve internship application history
    for all applicants (HR dashboard).
    """

    return _query_history(
        user_id=None,
        date_filter=date_filter,
        status_filter=status_filter
    )


def get_applicant_internship_history(
    user_id,
    date_filter="",
    status_filter="all"
):
    """
    Retrieve internship application history
    for a specific applicant.
    """

    return _query_history(
        user_id=user_id,
        date_filter=date_filter,
        status_filter=status_filter
    )
