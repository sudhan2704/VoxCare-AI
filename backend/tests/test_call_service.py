import pytest

from sqlalchemy.exc import IntegrityError

from app.services.call_service import (
    create_call_record,
    is_duplicate_reference_error
)

from app.models.call import Call
from app.schemas.call import CallCreate
from app.services.call_service import (
    create_call_record,
    is_duplicate_reference_error
)

def test_create_call_rolls_back_on_unexpected_database_error(
    db_session,
    monkeypatch
):
    # step 1: Create a valid call data
    call_data = CallCreate(
        call_reference= "TEST-1001",
        agent_name="Test_Agent",
        transcript="Customer requested appointment information."
    )
       # Step 2: Save original rollback method
    original_rollback = db_session.rollback
    rollback_called = False

    # Step 3: Simulate commit failure
    def fake_commit():
        raise RuntimeError("Simulated database failure")

    # Step 4: Track rollback
    def fake_rollback():
        nonlocal rollback_called
        rollback_called = True
        original_rollback()

    # Step 5: Replace database methods temporarily
    monkeypatch.setattr(db_session, "commit", fake_commit)
    monkeypatch.setattr(db_session, "rollback", fake_rollback)

    # Step 6: Verify exception
    with pytest.raises(
        RuntimeError,
        match="Simulated database failure"
    ):
        create_call_record(db_session, call_data)

    # Step 7: Verify rollback
    assert rollback_called is True

    # Step 8: Verify no call was saved
    assert db_session.query(Call).count() == 0
def test_non_duplicate_integrity_error_is_not_classified_as_duplicate():
    original_error = Exception(
        "FOREIGN KEY constraint failed"
    )

    integrity_error = IntegrityError(
        "INSERT statement",
        {},
        original_error
    )

    result = is_duplicate_reference_error(integrity_error)

    assert result is False