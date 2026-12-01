from models import fetch_records, insert_record


def get_user_by_email(email):
    """Look up a user record by email address."""
    rows = fetch_records(
        """
        SELECT id, name, email, password, role, qualification
        FROM users
        WHERE email = :email
        LIMIT 1
        """,
        {"email": email},
    )
    return rows[0] if rows else None


def create_applicant(name, email, password, qualification):
    """Create a new user account with the Applicant role."""
    return insert_record(
        """
        INSERT INTO users (name, email, password, role, qualification)
        VALUES (:name, :email, :password, 'Applicant', :qualification)
        """,
        {
            "name": name,
            "email": email,
            "password": password,
            "qualification": qualification,
        },
    )


def authenticate_user(email, password):
    """Verify credentials and return a user summary dict, or None on failure."""
    user = get_user_by_email(email)
    if not user or user["password"] != password:
        return None
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
    }
