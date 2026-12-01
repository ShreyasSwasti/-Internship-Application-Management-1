from sqlalchemy.exc import SQLAlchemyError

from models import delete_record, fetch_records, insert_record, update_record

VALID_INTERNSHIP_STATUSES = ("Active", "Inactive")


def validate_internship_form(title, department, duration, openings, status):
    """Validate internship create/edit fields and return a list of error messages."""
    errors = []
    clean_title = (title or "").strip()
    clean_department = (department or "").strip()
    clean_duration = (duration or "").strip()
    clean_openings = (str(openings) if openings is not None else "").strip()
    clean_status = (status or "").strip()

    if not clean_title:
        errors.append("Internship title is required.")
    if not clean_department:
        errors.append("Department is required.")
    if not clean_duration:
        errors.append("Duration is required.")

    if not clean_openings:
        errors.append("Openings is required.")
    elif not clean_openings.isdigit():
        errors.append("Openings must be a valid number.")

    if not clean_status:
        errors.append("Status is required.")
    elif clean_status not in VALID_INTERNSHIP_STATUSES:
        errors.append("Please select a valid status.")

    return errors


def insert_internship_record(title, department, duration, openings, status):
    """Insert a new internship record and return its id."""
    return insert_record(
        """
        INSERT INTO internships (title, department, duration, openings, status)
        VALUES (:title, :department, :duration, :openings, :status)
        """,
        {
            "title": title.strip(),
            "department": department.strip(),
            "duration": duration.strip(),
            "openings": int(str(openings).strip()),
            "status": status.strip(),
        },
    )


def get_internship_records(title_search="", department_filter="", duration_filter=""):
    """Return internships filtered by optional title search, department, and duration."""
    clauses = []
    params = {}

    clean_title = (title_search or "").strip()
    clean_dept = (department_filter or "").strip()
    clean_dur = (duration_filter or "").strip()

    if clean_title:
        clauses.append("title LIKE :title_search")
        params["title_search"] = f"%{clean_title}%"
    if clean_dept and clean_dept != "All Departments":
        clauses.append("department = :department_filter")
        params["department_filter"] = clean_dept
    if clean_dur and clean_dur != "All Durations":
        clauses.append("duration = :duration_filter")
        params["duration_filter"] = clean_dur

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = fetch_records(
        f"""
        SELECT id, title, department, duration, openings, status
        FROM internships
        {where_sql}
        ORDER BY id DESC
        """,
        params,
    )
    records = []
    for row in rows:
        status_val = row.get("status") or "Active"
        records.append(
            {
                "id": row["id"],
                "internship_code": f"INT-{row['id']:03d}",
                "title": row["title"],
                "department": row["department"],
                "duration": row["duration"],
                "openings": row["openings"],
                "status": status_val,
                "status_label": status_val,
                "status_class": status_val.lower(),
            }
        )
    return records


def get_department_filter_options():
    """Return department dropdown options starting with All Departments."""
    rows = fetch_records(
        "SELECT DISTINCT department FROM internships WHERE department <> '' ORDER BY department ASC"
    )
    return ["All Departments"] + [row["department"] for row in rows]


def get_duration_filter_options():
    """Return duration dropdown options starting with All Durations."""
    rows = fetch_records(
        "SELECT DISTINCT duration FROM internships WHERE duration <> '' ORDER BY duration ASC"
    )
    return ["All Durations"] + [row["duration"] for row in rows]


def get_internship_by_id(internship_id):
    """Return one internship dict by id, or None if not found."""
    rows = fetch_records(
        """
        SELECT id, title, department, duration, openings, status
        FROM internships
        WHERE id = :internship_id
        LIMIT 1
        """,
        {"internship_id": internship_id},
    )
    return rows[0] if rows else None


def update_internship_record(internship_id, title, department, duration, openings, status):
    """Update all editable fields of an internship by id."""
    return update_record(
        """
        UPDATE internships
        SET title = :title,
            department = :department,
            duration = :duration,
            openings = :openings,
            status = :status
        WHERE id = :internship_id
        """,
        {
            "internship_id": internship_id,
            "title": title.strip(),
            "department": department.strip(),
            "duration": duration.strip(),
            "openings": int(str(openings).strip()),
            "status": status.strip(),
        },
    )


def internship_has_active_applications(internship_id):
    """Return True if the internship has Pending, Under Review, or Approved applications."""
    rows = fetch_records(
        """
        SELECT COUNT(*) AS cnt
        FROM internship_applications
        WHERE internship_id = :internship_id
          AND status IN ('Pending', 'Under Review', 'Approved')
        """,
        {"internship_id": internship_id},
    )
    return bool(rows and rows[0]["cnt"] > 0)


def delete_internship(internship_id):
    """Block deletion when active applications exist; otherwise delete the internship row."""
    if internship_has_active_applications(internship_id):
        return False, "blocked"
    try:
        deleted = delete_record(
            "DELETE FROM internships WHERE id = :internship_id",
            {"internship_id": internship_id},
        )
        return (deleted > 0), ("deleted" if deleted > 0 else "not_found")
    except SQLAlchemyError:
        return False, "blocked"
