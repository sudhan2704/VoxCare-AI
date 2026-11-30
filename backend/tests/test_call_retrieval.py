def test_get_call_by_id_returns_saved_call(client):

    payload = {
        "call_reference": "VC-TEST-GET",
        "agent_name": "Agent_Test",
        "transcript": "Customer requested appointment information."
    }

    # Create call
    created = client.post("/api/v1/calls/", json=payload)

    #verfiy creation 
    assert created.status_code == 200


    # Extract ID
    call_id = created.json()["id"]

    # Retrieve call
    response = client.get(f"/api/v1/calls/{call_id}")

    # Verify response
    assert response.status_code == 200
    assert response.json()["call_reference"] == payload["call_reference"]

def test_get_call_by_id_returns_404_when_missing(client):

    response = client.get("/api/v1/calls/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Call not found"

def test_get_call_by_id_returns_422_for_invalid_id(client):
    response = client.get("/api/v1/calls/abc")

    assert response.status_code == 422