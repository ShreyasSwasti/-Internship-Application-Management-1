from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from models import db


def execute_query(query, params=None):
    """Execute any SQL statement and commit the session."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result
    except SQLAlchemyError as error:
        db.session.rollback()
        raise error
    except Exception as error:
        db.session.rollback()
        raise error


def insert_record(query, params=None):
    """Insert a row, commit, and return the newly created row id."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.lastrowid
    except SQLAlchemyError as error:
        db.session.rollback()
        raise error
    except Exception as error:
        db.session.rollback()
        raise error


def update_record(query, params=None):
    """Update rows, commit, and return the affected row count."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount
    except SQLAlchemyError as error:
        db.session.rollback()
        raise error
    except Exception as error:
        db.session.rollback()
        raise error


def delete_record(query, params=None):
    """Delete rows, commit, and return the deleted row count."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount
    except SQLAlchemyError as error:
        db.session.rollback()
        raise error
    except Exception as error:
        db.session.rollback()
        raise error


def fetch_records(query, params=None):
    """Run a SELECT statement and return a list of row dicts."""
    try:
        result = db.session.execute(text(query), params or {})
        return [dict(row) for row in result.mappings().all()]
    except SQLAlchemyError as error:
        db.session.rollback()
        raise error
    except Exception as error:
        db.session.rollback()
        raise error
