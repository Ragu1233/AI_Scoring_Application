"""Tests for the /score endpoint — happy path and validation errors."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

BASE_URL = "http://test"


@pytest.fixture
def valid_payload() -> dict:
    return {
        "land_area_acres": 5.0,
        "crop_type": "wheat",
        "repayment_history_score": 85,
        "annual_income_band": "2\u20135L",
    }


@pytest.mark.asyncio
async def test_happy_path(valid_payload: dict):
    """A well-formed request should return 200 with all expected fields."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=BASE_URL
    ) as client:
        resp = await client.post("/score", json=valid_payload)

    assert resp.status_code == 200
    body = resp.json()

    assert "request_id" in body
    assert 0 <= body["score"] <= 100
    assert isinstance(body["reason_codes"], list)
    assert len(body["reason_codes"]) == 3
    assert "timestamp" in body


@pytest.mark.asyncio
async def test_missing_field():
    """Omitting a required field should return 422."""
    incomplete = {
        "land_area_acres": 5.0,
        # crop_type missing
        "repayment_history_score": 50,
        "annual_income_band": "<2L",
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=BASE_URL
    ) as client:
        resp = await client.post("/score", json=incomplete)

    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_negative_land_area():
    """Negative land_area_acres should return 422."""
    payload = {
        "land_area_acres": -1,
        "crop_type": "rice",
        "repayment_history_score": 50,
        "annual_income_band": ">10L",
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=BASE_URL
    ) as client:
        resp = await client.post("/score", json=payload)

    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_invalid_income_band():
    """An income band not in the enum should return 422."""
    payload = {
        "land_area_acres": 2,
        "crop_type": "maize",
        "repayment_history_score": 60,
        "annual_income_band": "999L",
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=BASE_URL
    ) as client:
        resp = await client.post("/score", json=payload)

    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_repayment_out_of_range():
    """repayment_history_score > 100 should return 422."""
    payload = {
        "land_area_acres": 4,
        "crop_type": "cotton",
        "repayment_history_score": 150,
        "annual_income_band": "5\u201310L",
    }
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=BASE_URL
    ) as client:
        resp = await client.post("/score", json=payload)

    assert resp.status_code == 422
