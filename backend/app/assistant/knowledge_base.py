from __future__ import annotations
from typing import Dict, List

NASA_HRP_HAZARDS: Dict[str, Dict[str, str]] = {
    "RADIATION": {
        "title": "Space Radiation (Galactic Cosmic Rays & Solar Particle Events)",
        "summary": "High-energy protons and HZE nuclei outside Earth's protective magnetosphere.",
        "clinical_risks": "Acute radiation syndrome, degenerative tissue damage, long-term carcinogenesis, central nervous system degradation.",
        "mitigation": "Cabin storm shelters, polyethylene shielding, active dosimetry monitoring, adherence to ALARA (As Low As Reasonably Achievable) principles.",
    },
    "ALTERED_GRAVITY": {
        "title": "Altered Gravity Fields & Fluid Shift Dynamics",
        "summary": "Weightlessness and transition through microgravity, lunar (1/6g), and martian (3/8g) environments.",
        "clinical_risks": "Spaceflight Associated Neuro-ocular Syndrome (SANS), cephalic fluid redistribution, bone mineral density loss (1-1.5% per month), muscle atrophy, cardiovascular deconditioning and orthostatic intolerance.",
        "mitigation": "Daily resistive and aerobic exercise (ARED/T2), lower body negative pressure (LBNP), fluid loading protocols prior to re-entry.",
    },
    "ISOLATION_CONFINEMENT": {
        "title": "Isolation, Confinement & Circadian Desynchronization",
        "summary": "Long-duration confinement in restricted living spaces with artificial lighting cycles.",
        "clinical_risks": "Circadian rhythm disruption, cumulative sleep debt, cognitive fatigue, mood and performance decrements, interpersonal friction.",
        "mitigation": "Dynamic spectrum lighting regimens, strict 8-hour sleep schedules, cognitive behavioral monitoring, proactive AI assistant prompting.",
    },
    "HOSTILE_CLOSED_ENVIRONMENT": {
        "title": "Hostile Closed Habitat & Environmental Toxins",
        "summary": "Hermetically sealed spacecraft life support systems and EVA suits.",
        "clinical_risks": "CO2 hypercapnia symptoms (headache, lethargy), microbial shifts, airborne particulate irritation, suit depressurization barotrauma and sinus blocks.",
        "mitigation": "Continuous environmental trace contaminant scrubbing, high-efficiency particulate air filtration, mandatory pre-breathe ear/sinus checks before EVA.",
    },
    "DISTANCE_FROM_EARTH": {
        "title": "Distance from Earth & Communication Latency",
        "summary": "Deep space transit involving round-trip communication delays between 0 and 40 minutes.",
        "clinical_risks": "Loss of immediate Mission Control medical telemetry support, requirement for autonomous clinical decision-making during acute emergencies.",
        "mitigation": "Onboard autonomous clinical diagnostic algorithms, AI decision-support assistants, standardized emergency operational checklists.",
    },
}


def lookup_hazard_guidance(query: str) -> List[Dict[str, str]]:
    query_lower = query.lower()
    matches = []
    for key, data in NASA_HRP_HAZARDS.items():
        if (
            key.lower() in query_lower
            or any(term in query_lower for term in data["title"].lower().split())
            or any(term in query_lower for term in data["clinical_risks"].lower().split())
        ):
            matches.append({"hazard": key, **data})
    if not matches:
        # Default top hazard guidance
        matches.append({"hazard": "ALTERED_GRAVITY", **NASA_HRP_HAZARDS["ALTERED_GRAVITY"]})
    return matches

