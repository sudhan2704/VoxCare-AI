
from app.models.call import Call
from app.models.analysis import CallAnalysis


# Reusable helper function
def create_test_call(db_session, reference="TEST-1001"):
    call = Call(
        call_reference=reference,
        agent_name="Test_Agent",
        transcript="Customer requested appointment information."
    )

    db_session.add(call)
    db_session.commit()
    db_session.refresh(call)

    return call


# Test 1: Analysis history with records
def test_analysis_history_with_records(client, db_session):

    call = create_test_call(db_session)

    analysis = CallAnalysis(
        call_id=call.id,
        summary="Customer requested appointment information.",
        customer_intent="appointment_status",
        sentiment="neutral",
        follow_up_required=False,
        analysis_method="rule_based"
    )

    db_session.add(analysis)
    db_session.commit()

    response = client.get(
        f"/api/v1/calls/{call.id}/analyses"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["call_id"] == call.id
    assert data["total_analyses"] == 1
    assert len(data["analyses"]) == 1
    assert data["analyses"][0]["sentiment"] == "neutral"


# Test 2: Analysis history without records
def test_analysis_history_without_records(client, db_session):

    call = create_test_call(db_session)

    response = client.get(
        f"/api/v1/calls/{call.id}/analyses"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["call_id"] == call.id
    assert data["total_analyses"] == 0
    assert data["analyses"] == []


# Test 3: Invalid call ID
def test_analysis_history_invalid_call(client):

    response = client.get("/api/v1/calls/999/analyses")

    assert response.status_code == 404
    assert response.json()["detail"] == "Call not found"


# Test 4: Newest analysis first
def test_analysis_history_newest_first(client, db_session):

    call = create_test_call(db_session)

    first_analysis = CallAnalysis(
        call_id=call.id,
        summary="First analysis",
        customer_intent="appointment_status",
        sentiment="neutral",
        follow_up_required=False,
        analysis_method="rule_based"
    )

    second_analysis = CallAnalysis(
        call_id=call.id,
        summary="Second analysis",
        customer_intent="appointment_status",
        sentiment="negative",
        follow_up_required=True,
        analysis_method="rule_based"
    )

    db_session.add_all([
        first_analysis,
        second_analysis
    ])
    db_session.commit()

    response = client.get(
        f"/api/v1/calls/{call.id}/analyses"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_analyses"] == 2
    assert data["analyses"][0]["id"] == second_analysis.id
    assert data["analyses"][1]["id"] == first_analysis.id


# Test 5: Analysis history data isolation
def test_analysis_history_returns_only_requested_call_analyses(
    client,
    db_session
):

    # Step 1: Create two different calls
    call1 = create_test_call(db_session, "TEST-2001")
    call2 = create_test_call(db_session, "TEST-2002")

    # Step 2: Create first analysis
    analysis1 = CallAnalysis(
        call_id=call1.id,
        summary="First call analysis",
        customer_intent="appointment_status",
        sentiment="neutral",
        follow_up_required=False,
        analysis_method="rule_based"
    )

    # Step 3: Create second analysis
    analysis2 = CallAnalysis(
        call_id=call2.id,
        summary="Second call analysis",
        customer_intent="appointment_status",
        sentiment="negative",
        follow_up_required=True,
        analysis_method="rule_based"
    )

    # Step 4: Save both analyses
    db_session.add_all([analysis1, analysis2])
    db_session.commit()

    # Step 5: Request first call's analysis history
    response = client.get(
        f"/api/v1/calls/{call1.id}/analyses"
    )

    # Step 6: Verify response
    assert response.status_code == 200

    data = response.json()

    assert data["call_id"] == call1.id
    assert data["total_analyses"] == 1
    assert len(data["analyses"]) == 1 
    assert data["analyses"][0]["summary"] == "First call analysis"
