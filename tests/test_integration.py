import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_full_workflow(client: AsyncClient):
    """Full integration test: register -> create org -> add contact -> create deal -> create task -> analytics"""

    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "owner@example.com",
            "password": "StrongPassword123",
            "name": "Owner User",
            "organization_name": "Acme Inc",
        },
    )
    assert register_response.status_code == 201
    tokens = register_response.json()
    access_token = tokens["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    orgs_response = await client.get("/api/v1/organizations/me", headers=headers)
    assert orgs_response.status_code == 200
    orgs_data = orgs_response.json()
    assert len(orgs_data["organizations"]) == 1
    organization_id = orgs_data["organizations"][0]["id"]
    org_headers = {**headers, "X-Organization-Id": str(organization_id)}

    contact_response = await client.post(
        "/api/v1/contacts",
        json={
            "name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+123456789",
        },
        headers=org_headers,
    )
    assert contact_response.status_code == 201
    contact_data = contact_response.json()
    contact_id = contact_data["id"]

    deal_response = await client.post(
        "/api/v1/deals",
        json={
            "contact_id": contact_id,
            "title": "Website redesign",
            "amount": 10000.0,
            "currency": "EUR",
        },
        headers=org_headers,
    )
    assert deal_response.status_code == 201
    deal_data = deal_response.json()
    deal_id = deal_data["id"]
    assert deal_data["status"] == "new"
    assert deal_data["stage"] == "qualification"

    task_response = await client.post(
        "/api/v1/tasks",
        json={
            "deal_id": deal_id,
            "title": "Call client",
            "description": "Discuss proposal details",
            "due_date": "2025-12-31",
        },
        headers=org_headers,
    )
    assert task_response.status_code == 201
    task_data = task_response.json()
    assert task_data["is_done"] is False

    update_deal_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={
            "status": "won",
            "stage": "closed",
        },
        headers=org_headers,
    )
    assert update_deal_response.status_code == 200
    updated_deal = update_deal_response.json()
    assert updated_deal["status"] == "won"

    activities_response = await client.get(
        f"/api/v1/deals/{deal_id}/activities",
        headers=org_headers,
    )
    assert activities_response.status_code == 200
    activities_data = activities_response.json()
    assert len(activities_data["items"]) > 0

    summary_response = await client.get(
        "/api/v1/analytics/deals/summary",
        headers=org_headers,
    )
    assert summary_response.status_code == 200
    summary_data = summary_response.json()
    assert "by_status" in summary_data
    assert "won_avg_amount" in summary_data

    funnel_response = await client.get(
        "/api/v1/analytics/deals/funnel",
        headers=org_headers,
    )
    assert funnel_response.status_code == 200
    funnel_data = funnel_response.json()
    assert "by_stage" in funnel_data
    assert "conversion" in funnel_data


@pytest.mark.asyncio
async def test_deal_validation_rules(client: AsyncClient):
    """Test business rules for deals"""

    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "validator@example.com",
            "password": "StrongPassword123",
            "name": "Validator User",
            "organization_name": "Validator Org",
        },
    )
    tokens = register_response.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    orgs_response = await client.get("/api/v1/organizations/me", headers=headers)
    organization_id = orgs_response.json()["organizations"][0]["id"]
    org_headers = {**headers, "X-Organization-Id": str(organization_id)}

    contact_response = await client.post(
        "/api/v1/contacts",
        json={"name": "Test Contact", "email": "contact@example.com"},
        headers=org_headers,
    )
    contact_id = contact_response.json()["id"]

    deal_response = await client.post(
        "/api/v1/deals",
        json={
            "contact_id": contact_id,
            "title": "Test Deal",
            "amount": 5000.0,
            "currency": "USD",
        },
        headers=org_headers,
    )
    deal_id = deal_response.json()["id"]

    update_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={"status": "won", "amount": 0},
        headers=org_headers,
    )
    assert update_response.status_code == 400

    update_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={"status": "won", "amount": 1000.0},
        headers=org_headers,
    )
    assert update_response.status_code == 200


@pytest.mark.asyncio
async def test_contact_deletion_rule(client: AsyncClient):
    """Test that contact with deals cannot be deleted"""

    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "deleter@example.com",
            "password": "StrongPassword123",
            "name": "Deleter User",
            "organization_name": "Deleter Org",
        },
    )
    tokens = register_response.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    orgs_response = await client.get("/api/v1/organizations/me", headers=headers)
    organization_id = orgs_response.json()["organizations"][0]["id"]
    org_headers = {**headers, "X-Organization-Id": str(organization_id)}

    contact_response = await client.post(
        "/api/v1/contacts",
        json={"name": "Contact with Deal", "email": "contact@example.com"},
        headers=org_headers,
    )
    contact_id = contact_response.json()["id"]

    deal_response = await client.post(
        "/api/v1/deals",
        json={
            "contact_id": contact_id,
            "title": "Test Deal",
            "amount": 1000.0,
        },
        headers=org_headers,
    )
    assert deal_response.status_code == 201

    delete_response = await client.delete(
        f"/api/v1/contacts/{contact_id}",
        headers=org_headers,
    )
    assert delete_response.status_code == 409

