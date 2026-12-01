
from sqlalchemy.orm import Query

from app.models.call import Call


def test_duplicate_call_triggers_integrity_error_and_rollback(
    client,
    db_session,
    monkeypatch
):
    # Step 1: Insert an existing call into the database
    existing_call = Call(
        call_reference="VC-INTEGRITY-001",
        agent_name="Agent_Test",
        transcript="Existing call transcript"
    )

    db_session.add(existing_call)
    db_session.commit()

    # Step 2: Prepare a duplicate request
    payload = {
        "call_reference": "VC-INTEGRITY-001",
        "agent_name": "Agent_Duplicate",
        "transcript": "Duplicate call transcript"
    }

    # Step 3: Temporarily bypass the route's duplicate pre-check
    with monkeypatch.context() as patch:
        patch.setattr(Query, "first", lambda self: None)

        response = client.post(
            "/api/v1/calls/",
            json=payload
        )

    # Step 4: Verify the API response
    assert response.status_code == 409
    assert response.json()["detail"] == "Call reference already exists"

    # Step 5: Verify rollback preserved only the original record
    total_calls = db_session.query(Call).count()

    assert total_calls == 1
