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
    return (status or "").strip().lower().replace(" ", "-")


def _format_date(value):
    if value is None:
        return ""
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    return str(value)[:10]


def _query_history(user_id=None, date_filter="", status_filter="all"):
    clauses = []
    params = {}

    if user_id is not None:
        clauses.append("ia.applicant_id = :user_id")
        params["user_id"] = user_id

    clean_date = (date_filter or "").strip()
    if clean_date:
        clauses.append("ia.application_date = :date_filter")
        params["date_filter"] = clean_date

    clean_status = (status_filter or "").strip()
    if clean_status and clean_status.lower() not in ("all", "all status"):
        clauses.append("LOWER(ia.status) = LOWER(:status_filter)")
        params["status_filter"] = clean_status

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

    rows = fetch_records(
        f"""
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
        INNER JOIN users u ON ia.applicant_id = u.id
        INNER JOIN internships i ON ia.internship_id = i.id
        {where_sql}
        ORDER BY ia.application_date DESC, ia.id DESC
        """,
        params,
    )

    records = []
    for row in rows:
        is_completed = row["status"] == "Completed"
        comp_date = row["completion_date"]
        comp_display = _format_date(comp_date) if (is_completed and comp_date) else "—"
        records.append(
            {
                "id": row["id"],
                "applicant_name": row["applicant_name"],
                "internship_title": row["internship_title"],
                "application_date": row["application_date"],
                "application_date_display": _format_date(row["application_date"]),
                "completion_date": comp_date,
                "completion_date_display": comp_display,
                "status": row["status"],
                "status_class": _status_to_class(row["status"]),
            }
        )
    return records


def get_hr_internship_history(date_filter="", status_filter="all"):
    """Return internship application history across all applicants."""
    return _query_history(user_id=None, date_filter=date_filter, status_filter=status_filter)


def get_applicant_internship_history(user_id, date_filter="", status_filter="all"):
    """Return internship application history for a single applicant."""
    return _query_history(user_id=user_id, date_filter=date_filter, status_filter=status_filter)
