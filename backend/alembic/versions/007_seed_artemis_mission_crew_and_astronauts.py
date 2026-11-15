"""007 seed artemis mission crew and astronauts

Revision ID: 007
Revises: 006
Create Date: 2026-11-14 22:30:00.000000

"""
from __future__ import annotations
from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "007"
down_revision: Union[str, None] = "006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB, "postgresql")

# Deterministic Seed Identifiers
MISSION_ID = uuid.UUID("a11e1111-0000-0000-0000-000000000001")
PROFILE_ID = uuid.UUID("a11e1111-0000-0000-0000-000000000002")
ENV_ID = uuid.UUID("a11e1111-0000-0000-0000-000000000003")
CREW_ID = uuid.UUID("a11e1111-0000-0000-0000-000000000004")
MEMBER_IDS = [
    uuid.UUID("a11e1111-0000-0000-0000-000000000011"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000012"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000013"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000014"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000015"),
]
TASK_IDS = [
    uuid.UUID("a11e1111-0000-0000-0000-000000000021"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000022"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000023"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000024"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000025"),
]
EVENT_IDS = [
    uuid.UUID("a11e1111-0000-0000-0000-000000000031"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000032"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000033"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000034"),
    uuid.UUID("a11e1111-0000-0000-0000-000000000035"),
]

# Table references for data manipulation
missions_table = sa.table(
    "missions",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("name", sa.String),
    sa.column("phase", sa.String),
    sa.column("duration_days", sa.Integer),
    sa.column("duration_hours", sa.Integer),
    sa.column("comm_delay_sec", sa.Integer),
    sa.column("status", sa.String),
)

mission_profiles_table = sa.table(
    "mission_profiles",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("mission_id", sa.Uuid(as_uuid=True)),
    sa.column("eclss_description", sa.Text),
    sa.column("mission_locations", json_type),
    sa.column("cabin_nominal_pressure_kpa", sa.Float),
    sa.column("o2_percentage", sa.Float),
    sa.column("co2_partial_pressure_mmhg", sa.Float),
    sa.column("cabin_temperature_celsius", sa.Float),
    sa.column("relative_humidity_percentage", sa.Float),
)

space_environments_table = sa.table(
    "space_environments",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("profile_id", sa.Uuid(as_uuid=True)),
    sa.column("surface_location_lat", sa.Float),
    sa.column("surface_location_lon", sa.Float),
    sa.column("surface_location_name", sa.String),
    sa.column("surface_temperature_kelvin", sa.Float),
    sa.column("temperature_gradient_k_per_hr", sa.Float),
    sa.column("micrometeoroid_flux", sa.Float),
    sa.column("dust_particulate_index", sa.Float),
    sa.column("cosmic_radiation_gcr_msv_day", sa.Float),
    sa.column("gravity_profile_g", sa.Float),
)

mission_tasks_table = sa.table(
    "mission_tasks",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("profile_id", sa.Uuid(as_uuid=True)),
    sa.column("task_id", sa.String),
    sa.column("title", sa.String),
    sa.column("description", sa.Text),
    sa.column("priority", sa.String),
    sa.column("estimated_duration_hours", sa.Float),
    sa.column("assigned_roles", json_type),
    sa.column("phase", sa.String),
    sa.column("order_index", sa.Integer),
)

schedule_events_table = sa.table(
    "schedule_events",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("profile_id", sa.Uuid(as_uuid=True)),
    sa.column("event_id", sa.String),
    sa.column("title", sa.String),
    sa.column("description", sa.Text),
    sa.column("event_type", sa.String),
    sa.column("severity_risk_level", sa.String),
    sa.column("scheduled_met_hours", sa.Float),
    sa.column("estimated_duration_hours", sa.Float),
    sa.column("requires_pre_objective_screening", sa.Boolean),
    sa.column("pre_screening_lead_time_hours", sa.Float),
)

crews_table = sa.table(
    "crews",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("mission_id", sa.Uuid(as_uuid=True)),
    sa.column("name", sa.String),
    sa.column("callsign", sa.String),
    sa.column("mission_type", sa.String),
)

crew_members_table = sa.table(
    "crew_members",
    sa.column("id", sa.Uuid(as_uuid=True)),
    sa.column("crew_id", sa.Uuid(as_uuid=True)),
    sa.column("name", sa.String),
    sa.column("callsign", sa.String),
    sa.column("role", sa.String),
    sa.column("baselines", json_type),
)


def upgrade() -> None:
    bind = op.get_bind()

    # Check if Artemis mission or MISSION_ID is already present
    existing_mission = bind.execute(
        sa.text("SELECT id FROM missions WHERE id = :id OR name = 'Artemis'"),
        {"id": str(MISSION_ID)},
    ).fetchone()

    if not existing_mission:
        # 1. Seed Artemis Mission
        op.bulk_insert(
            missions_table,
            [
                {
                    "id": MISSION_ID,
                    "name": "Artemis",
                    "phase": "LUNAR_SURFACE",
                    "duration_days": 30,
                    "duration_hours": 720,
                    "comm_delay_sec": 3,
                    "status": "ACTIVE",
                }
            ],
        )

        # 2. Seed Mission Profile with realistic values aligned with EPIC-003
        op.bulk_insert(
            mission_profiles_table,
            [
                {
                    "id": PROFILE_ID,
                    "mission_id": MISSION_ID,
                    "eclss_description": "Closed-loop Lunar Habitat Life Support System with Sabatier CO2 scrubbers and catalytic oxidizer.",
                    "mission_locations": ["LUNAR_SURFACE", "SHACKLETON_CRATER"],
                    "cabin_nominal_pressure_kpa": 101.3,
                    "o2_percentage": 20.9,
                    "co2_partial_pressure_mmhg": 2.5,
                    "cabin_temperature_celsius": 21.0,
                    "relative_humidity_percentage": 45.0,
                }
            ],
        )

        # 3. Seed Space Environment profile
        op.bulk_insert(
            space_environments_table,
            [
                {
                    "id": ENV_ID,
                    "profile_id": PROFILE_ID,
                    "surface_location_lat": -89.9,
                    "surface_location_lon": 0.0,
                    "surface_location_name": "Shackleton Crater Rim",
                    "surface_temperature_kelvin": 220.0,
                    "temperature_gradient_k_per_hr": 5.0,
                    "micrometeoroid_flux": 0.002,
                    "dust_particulate_index": 35.0,
                    "cosmic_radiation_gcr_msv_day": 0.45,
                    "gravity_profile_g": 0.166,
                }
            ],
        )

        # 4. Seed Artemis Crew assigned to Artemis Mission
        op.bulk_insert(
            crews_table,
            [
                {
                    "id": CREW_ID,
                    "mission_id": MISSION_ID,
                    "name": "Artemis Crew",
                    "callsign": "Valkyrie",
                    "mission_type": "SURFACE_EXPLORATION",
                }
            ],
        )

        # 5. Seed 5 Astronaut Profiles belonging to Artemis Crew, all with distinct roles
        op.bulk_insert(
            crew_members_table,
            [
                {
                    "id": MEMBER_IDS[0],
                    "crew_id": CREW_ID,
                    "name": "Commander Maya 'Nova' Lin",
                    "callsign": "Nova",
                    "role": "COMMANDER",
                    "baselines": {
                        "resting_heart_rate": 62,
                        "blood_pressure_systolic": 118,
                        "blood_pressure_diastolic": 76,
                        "target_sleep_hours": 8.0,
                    },
                },
                {
                    "id": MEMBER_IDS[1],
                    "crew_id": CREW_ID,
                    "name": "Elena Vance",
                    "callsign": "Falcon",
                    "role": "PILOT",
                    "baselines": {
                        "resting_heart_rate": 60,
                        "blood_pressure_systolic": 115,
                        "blood_pressure_diastolic": 75,
                        "target_sleep_hours": 8.0,
                    },
                },
                {
                    "id": MEMBER_IDS[2],
                    "crew_id": CREW_ID,
                    "name": "Alex Mercer",
                    "callsign": "Valkyrie",
                    "role": "FLIGHT_ENGINEER",
                    "baselines": {
                        "resting_heart_rate": 64,
                        "blood_pressure_systolic": 122,
                        "blood_pressure_diastolic": 78,
                        "target_sleep_hours": 7.5,
                    },
                },
                {
                    "id": MEMBER_IDS[3],
                    "crew_id": CREW_ID,
                    "name": "Dr. Aris Thorne",
                    "callsign": "Apex",
                    "role": "MISSION_SPECIALIST",
                    "baselines": {
                        "resting_heart_rate": 65,
                        "blood_pressure_systolic": 120,
                        "blood_pressure_diastolic": 80,
                        "target_sleep_hours": 7.5,
                    },
                },
                {
                    "id": MEMBER_IDS[4],
                    "crew_id": CREW_ID,
                    "name": "Dr. Macy Adams",
                    "callsign": "Ruby",
                    "role": "PAYLOAD_SPECIALIST",
                    "baselines": {
                        "resting_heart_rate": 68,
                        "blood_pressure_systolic": 120,
                        "blood_pressure_diastolic": 80,
                        "target_sleep_hours": 8.0,
                    },
                },
            ],
        )

    # 6. Seed Operational Tasks (Lunar Site Evaluation & Science Experiments)
    existing_tasks = bind.execute(
        sa.text("SELECT count(*) FROM mission_tasks WHERE profile_id = :pid"),
        {"pid": str(PROFILE_ID)},
    ).scalar()

    if not existing_tasks:
        op.bulk_insert(
            mission_tasks_table,
            [
                {
                    "id": TASK_IDS[0],
                    "profile_id": PROFILE_ID,
                    "task_id": "TSK-OPS-01",
                    "title": "Lunar Site Evaluation - Shackleton Rim Terrain & Hazard Survey",
                    "description": "Photometric and laser altimetry surface survey to evaluate slope stability, boulder clusters, and rover traversability.",
                    "priority": "HIGH",
                    "estimated_duration_hours": 3.0,
                    "assigned_roles": ["COMMANDER", "PILOT"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 1,
                },
                {
                    "id": TASK_IDS[1],
                    "profile_id": PROFILE_ID,
                    "task_id": "TSK-OPS-02",
                    "title": "Lunar Site Evaluation - Lander Plume Dispersal & Berm Integrity",
                    "description": "LiDAR and photographic inspection of landing pad ground scour, thermal erosion, and regolith ejecta berms.",
                    "priority": "MEDIUM",
                    "estimated_duration_hours": 2.5,
                    "assigned_roles": ["FLIGHT_ENGINEER"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 2,
                },
                {
                    "id": TASK_IDS[2],
                    "profile_id": PROFILE_ID,
                    "task_id": "TSK-SCI-01",
                    "title": "Science Experiment - Cryogenic Volatile & Water-Ice Spectrometry",
                    "description": "Mass spectrometry and gas chromatography analysis of permanently shadowed core samples sealed at cryogenic temperatures.",
                    "priority": "CRITICAL",
                    "estimated_duration_hours": 4.0,
                    "assigned_roles": ["MISSION_SPECIALIST", "PAYLOAD_SPECIALIST"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 3,
                },
                {
                    "id": TASK_IDS[3],
                    "profile_id": PROFILE_ID,
                    "task_id": "TSK-SCI-02",
                    "title": "Science Experiment - Surface Biological Assay & GCR Dosimetry",
                    "description": "Cellular viability assays of microbial test beds and passive cosmic radiation track detector readouts under lunar surface gravity.",
                    "priority": "HIGH",
                    "estimated_duration_hours": 3.5,
                    "assigned_roles": ["PAYLOAD_SPECIALIST", "MISSION_SPECIALIST"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 4,
                },
                {
                    "id": TASK_IDS[4],
                    "profile_id": PROFILE_ID,
                    "task_id": "TSK-SCI-03",
                    "title": "Science Experiment - Regolith Tribocharge & Dust Nanotoxicity",
                    "description": "Electrostatic adhesion quantification and particulate toxicity monitoring during suit airlock transfer.",
                    "priority": "MEDIUM",
                    "estimated_duration_hours": 2.0,
                    "assigned_roles": ["FLIGHT_ENGINEER", "PAYLOAD_SPECIALIST"],
                    "phase": "LUNAR_SURFACE",
                    "order_index": 5,
                },
            ],
        )

    # 7. Seed Scheduled Events (Multiple EVAs & Habitation Maintenance)
    existing_events = bind.execute(
        sa.text("SELECT count(*) FROM schedule_events WHERE profile_id = :pid"),
        {"pid": str(PROFILE_ID)},
    ).scalar()

    if not existing_events:
        op.bulk_insert(
            schedule_events_table,
            [
                {
                    "id": EVENT_IDS[0],
                    "profile_id": PROFILE_ID,
                    "event_id": "EVT-EVA-01",
                    "title": "EVA 1 - Shackleton Crater Rim Geologic Traverse",
                    "description": "Sortie to permanently shadowed boundary for regolith trenching and baseline geodetic marker placement.",
                    "event_type": "EVA",
                    "severity_risk_level": "HAZARDOUS",
                    "scheduled_met_hours": 48.0,
                    "estimated_duration_hours": 6.5,
                    "requires_pre_objective_screening": True,
                    "pre_screening_lead_time_hours": 12.0,
                },
                {
                    "id": EVENT_IDS[1],
                    "profile_id": PROFILE_ID,
                    "event_id": "EVT-EVA-02",
                    "title": "EVA 2 - Deep Core Extraction & Seismic Array Deployment",
                    "description": "Subsurface regolith rotary percussive drilling to 2.5m depth and deployment of autonomous seismometers.",
                    "event_type": "EVA",
                    "severity_risk_level": "HAZARDOUS",
                    "scheduled_met_hours": 120.0,
                    "estimated_duration_hours": 6.0,
                    "requires_pre_objective_screening": True,
                    "pre_screening_lead_time_hours": 12.0,
                },
                {
                    "id": EVENT_IDS[2],
                    "profile_id": PROFILE_ID,
                    "event_id": "EVT-EVA-03",
                    "title": "EVA 3 - Polar Solar Array Inspection & Mast Servicing",
                    "description": "Photovoltaic mast dust clearing, articulation gearbox lubrication, and optical sensor calibration.",
                    "event_type": "EVA",
                    "severity_risk_level": "ELEVATED",
                    "scheduled_met_hours": 240.0,
                    "estimated_duration_hours": 4.5,
                    "requires_pre_objective_screening": True,
                    "pre_screening_lead_time_hours": 12.0,
                },
                {
                    "id": EVENT_IDS[3],
                    "profile_id": PROFILE_ID,
                    "event_id": "EVT-HAB-01",
                    "title": "Habitat Maintenance - ECLSS Scrubber & Catalytic Sorbent Overhaul",
                    "description": "Exchange of primary trace contaminant catalytic beds and regenerative LiOH canister reconditioning.",
                    "event_type": "HABITATION_MAINTENANCE",
                    "severity_risk_level": "ROUTINE",
                    "scheduled_met_hours": 168.0,
                    "estimated_duration_hours": 3.5,
                    "requires_pre_objective_screening": False,
                    "pre_screening_lead_time_hours": 24.0,
                },
                {
                    "id": EVENT_IDS[4],
                    "profile_id": PROFILE_ID,
                    "event_id": "EVT-HAB-02",
                    "title": "Habitat Maintenance - Equipment Airlock Hatch Gasket Calibration",
                    "description": "Ultrasonic seal inspection and pressure equalization valve cycle verification for dual-chamber airlock.",
                    "event_type": "HABITATION_MAINTENANCE",
                    "severity_risk_level": "ROUTINE",
                    "scheduled_met_hours": 312.0,
                    "estimated_duration_hours": 2.5,
                    "requires_pre_objective_screening": False,
                    "pre_screening_lead_time_hours": 24.0,
                },
            ],
        )


def downgrade() -> None:
    # Remove seeded records in reverse topological dependency order
    op.execute(
        schedule_events_table.delete().where(
            schedule_events_table.c.profile_id == PROFILE_ID
        )
    )
    op.execute(
        mission_tasks_table.delete().where(
            mission_tasks_table.c.profile_id == PROFILE_ID
        )
    )
    op.execute(
        crew_members_table.delete().where(
            crew_members_table.c.id.in_(MEMBER_IDS)
        )
    )
    op.execute(
        crews_table.delete().where(
            crews_table.c.id == CREW_ID
        )
    )
    op.execute(
        space_environments_table.delete().where(
            space_environments_table.c.id == ENV_ID
        )
    )
    op.execute(
        mission_profiles_table.delete().where(
            mission_profiles_table.c.id == PROFILE_ID
        )
    )
    op.execute(
        missions_table.delete().where(
            missions_table.c.id == MISSION_ID
        )
    )
