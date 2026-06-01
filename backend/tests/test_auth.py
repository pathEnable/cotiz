import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_organization(client: AsyncClient):
    response = await client.post(
        "/api/auth/register",
        json={
            "name": "Test Org",
            "org_type": "association",
            "admin_email": "admin@test.com",
            "admin_password": "password123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Org"
    assert data["org_type"] == "association"

@pytest.mark.asyncio
async def test_login(client: AsyncClient):
    # First register
    await client.post(
        "/api/auth/register",
        json={
            "name": "Test Org 2",
            "org_type": "tontine",
            "admin_email": "admin2@test.com",
            "admin_password": "password123"
        }
    )
    
    # Then login
    response = await client.post(
        "/api/auth/login",
        data={
            "username": "admin2@test.com",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
