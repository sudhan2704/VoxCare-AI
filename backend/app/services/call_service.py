from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.call import Call
from app.schemas.call import CallCreate


class DuplicateCallReferenceError(Exception):
    pass


def is_duplicate_reference_error(error: IntegrityError) -> bool:
    original_error = error.orig
    error_message = str(original_error).lower()

    # SQLite error
    if "calls.call_reference" in error_message:
        return True

    # PostgreSQL error
    diagnostic = getattr(original_error, "diag", None)
    constraint_name = getattr(
        diagnostic,
        "constraint_name",
        None
    )

    return constraint_name == "calls_call_reference_key"


def create_call_record(
    db: Session,
    call_data: CallCreate
) -> Call:

    existing_call = db.query(Call).filter(
        Call.call_reference == call_data.call_reference
    ).first()

    if existing_call:
        raise DuplicateCallReferenceError

    new_call = Call(**call_data.model_dump())

    try:
        db.add(new_call)
        db.commit()
        db.refresh(new_call)

    except IntegrityError as error:
        db.rollback()

        if is_duplicate_reference_error(error):
            raise DuplicateCallReferenceError from error

        raise

    except Exception:
        db.rollback()
        raise

    return new_call