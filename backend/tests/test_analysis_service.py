import pytest

from app.models.call import Call
from app.models.analysis import CallAnalysis
from app.services.analysis_service import create_call_analysis


def test_analysis_rolls_back_on_database_error(
    db_session,
    monkeypatch
):
    # Step 1: Create a test call
    call = Call(
        call_reference="TEST-1001",
        agent_name="Test_Agent",
        transcript="Customer requested appointment information."
    )

    # Step 2: Save the call
    db_session.add(call)
    db_session.commit()
    db_session.refresh(call)

    # Step 3: Save original rollback method
    original_rollback = db_session.rollback
    rollback_called = False

    # Step 4: Simulate commit failure
    def fake_commit():
        raise RuntimeError("Analysis database failure")

    # Step 5: Track rollback execution
    def fake_rollback():
        nonlocal rollback_called

        rollback_called = True
        original_rollback()

    # Step 6: Replace database methods
    monkeypatch.setattr(
        db_session,
        "commit",
        fake_commit
    )

    monkeypatch.setattr(
        db_session,
        "rollback",
        fake_rollback
    )

    # Step 7: Verify exception is raised
    with pytest.raises(
        RuntimeError,
        match="Analysis database failure"
    ):
        create_call_analysis(db_session, call.id)
            # Step 8: Verify rollback was executed
    assert rollback_called is True

    # Step 9: Verify no analysis record was saved
    assert db_session.query(CallAnalysis).count() == 0
    
