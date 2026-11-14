from __future__ import annotations
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_vital_guidance_tonometry(client: AsyncClient):
    res = await client.get("/api/assessments/guidance/tonometry_iop")
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["vital_type"] == "tonometry_iop"
    assert "Intraocular Pressure" in data["display_title"]
    assert data["target_hazard"] == "SANS_NEURO_OCULAR"
    assert len(data["steps"]) == 5
    assert len(data["equipment_list"]) >= 3
    # Step 1 check
    step1 = data["steps"][0]
    assert step1["step_number"] == 1
    assert "rebound tonometer" in step1["instruction"].lower()
    assert len(step1["microgravity_technique"]) > 0


@pytest.mark.asyncio
async def test_get_all_eight_vital_guidance_types(client: AsyncClient):
    expected_types = [
        "tonometry_iop",
        "pulse_oximetry_spo2",
        "orthostatic_stand_test",
        "joint_ultrasound_rom",
        "blood_pressure",
        "heart_rate",
        "body_temperature",
        "blood_glucose",
    ]
    for vtype in expected_types:
        res = await client.get(f"/api/assessments/guidance/{vtype}")
        assert res.status_code == 200, f"Failed for {vtype}: {res.text}"
        data = res.json()
        assert data["vital_type"] == vtype
        assert len(data["steps"]) >= 3
        assert data["total_estimated_minutes"] >= 1


@pytest.mark.asyncio
async def test_vital_guidance_aliases(client: AsyncClient):
    aliases = [
        ("iop", "tonometry_iop"),
        ("spo2", "pulse_oximetry_spo2"),
        ("bp", "blood_pressure"),
        ("orthostatic", "orthostatic_stand_test"),
        ("pocus", "joint_ultrasound_rom"),
        ("glucose", "blood_glucose"),
    ]
    for alias, canonical in aliases:
        res = await client.get(f"/api/assessments/guidance/{alias}")
        assert res.status_code == 200, f"Failed for alias {alias}: {res.text}"
        assert res.json()["vital_type"] == canonical


@pytest.mark.asyncio
async def test_vital_guidance_timed_seconds(client: AsyncClient):
    res = await client.get("/api/assessments/guidance/orthostatic_stand_test")
    assert res.status_code == 200
    data = res.json()
    steps = data["steps"]
    # Step 1 should be 300s rest
    assert steps[0]["timed_seconds"] == 300
    # Step 4 should be 180s standing wait
    assert steps[3]["timed_seconds"] == 180


@pytest.mark.asyncio
async def test_vital_guidance_not_found(client: AsyncClient):
    res = await client.get("/api/assessments/guidance/nonexistent_vital_type")
    assert res.status_code == 404
    data = res.json()
    assert "not found" in data["detail"].lower()


@pytest.mark.asyncio
async def test_list_all_vital_guidance(client: AsyncClient):
    res = await client.get("/api/assessments/guidance")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) == 8
