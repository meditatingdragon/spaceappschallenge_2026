from __future__ import annotations
from typing import Dict, List, Optional
from app.guidance.schemas import MeasurementGuidanceStep, VitalGuidanceResponse

_GUIDANCE_CATALOG: Dict[str, VitalGuidanceResponse] = {
    "tonometry_iop": VitalGuidanceResponse(
        vital_type="tonometry_iop",
        display_title="Handheld Rebound Tonometry (Intraocular Pressure)",
        description=(
            "Quantitative measurement of intraocular pressure (IOP) using a microgravity-qualified "
            "rebound tonometer to screen for Spaceflight-Associated Neuro-ocular Syndrome (SANS) "
            "and cephalic fluid-shift hypertension."
        ),
        target_hazard="SANS_NEURO_OCULAR",
        nominal_range_label="10.0 - 21.0 mmHg (Bilateral delta <= 3.0 mmHg)",
        equipment_list=[
            "Handheld Rebound Tonometer (ICare PRO or equivalent)",
            "Single-Use Sterile Disposable Probe",
            "Alcohol Prep Wipe",
            "Restraint Harness / Foot Loop",
        ],
        total_estimated_minutes=4,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Equipment Inspection & Sterile Probe Loading",
                instruction=(
                    "Retrieve the rebound tonometer from the medical kit. Inspect the optical alignment collar. "
                    "Uncap a sterile single-use probe without touching the tip and slide it into the probe base until it clicks."
                ),
                equipment_needed=["Handheld Rebound Tonometer", "Single-Use Sterile Disposable Probe"],
                anatomical_focus="Device / Sterile Probe",
                caution_note="Do not reuse rebound probes. Keep discarded probes tethered to avoid free-floating sharp FOD.",
                timed_seconds=None,
                microgravity_technique="Anchor yourself using foot loops to prevent rotational drift during probe insertion.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Astronaut Positioning & Stabilization",
                instruction=(
                    "Ensure astronaut is securely anchored in a seated upright posture. "
                    "Keep head neutral and fixate eyes forward on a stationary target at eye level."
                ),
                equipment_needed=["Restraint Harness / Foot Loop"],
                anatomical_focus="Head & Central Gaze",
                caution_note="Avoid squinting, neck flexion, or breath-holding (Valsalva), which falsely elevates ocular venous pressure.",
                timed_seconds=None,
                microgravity_technique="Use both foot restraints and thigh strap to isolate involuntary micro-drifts.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Right Eye (OD) Optical Alignment",
                instruction=(
                    "Hold the tonometer horizontally, perpendicular to the central cornea at a distance of 4 to 8 mm. "
                    "Verify the alignment LED indicator glows solid green, indicating proper angle and distance."
                ),
                equipment_needed=["Handheld Rebound Tonometer"],
                anatomical_focus="Right Cornea (OD)",
                caution_note="If indicator is red, adjust distance. Never touch cornea with device housing.",
                timed_seconds=None,
                microgravity_technique="Brace your thumb or hypothenar eminence gently on the astronaut's zygomatic arch for tactile stabilization.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Right Eye Measurement Actuation",
                instruction=(
                    "Press and hold the measurement trigger. The device will fire 6 consecutive gentle micro-rebounds "
                    "and emit a double-beep confirmation upon valid reading capture."
                ),
                equipment_needed=["Handheld Rebound Tonometer"],
                anatomical_focus="Right Cornea (OD)",
                caution_note="If an error tone sounds, discard probe and repeat alignment.",
                timed_seconds=None,
                microgravity_technique="Maintain light, steady perpendicular contact without applying forward pressure.",
            ),
            MeasurementGuidanceStep(
                step_number=5,
                title="Left Eye (OS) Bilateral Measurement & Ejection",
                instruction=(
                    "Repeat the alignment and actuation sequence on the left eye (OS). Verify bilateral difference is <= 3.0 mmHg. "
                    "Press the probe release button directly into the biohazard sharps pouch."
                ),
                equipment_needed=["Handheld Rebound Tonometer", "Biohazard Sharps Pouch"],
                anatomical_focus="Left Cornea (OS)",
                caution_note="Immediate ejection prevents probe contamination or accidental floating into cabin atmosphere.",
                timed_seconds=None,
                microgravity_technique="Eject directly into sealed pouch opening; do not allow probe to release into free air.",
            ),
        ],
    ),
    "pulse_oximetry_spo2": VitalGuidanceResponse(
        vital_type="pulse_oximetry_spo2",
        display_title="Pulse Oximetry & Plethysmography (SpO2 & RR)",
        description=(
            "Assessment of arterial hemoglobin oxygen saturation and respiratory stability to monitor "
            "for cabin hypercapnia (elevated CO2) and hypoxia risks in sealed habitats."
        ),
        target_hazard="HOSTILE_CLOSED_ENVIRONMENT",
        nominal_range_label="96.0% - 100.0% SpO2 (RR: 12 - 20 bpm)",
        equipment_list=[
            "Medical Grade Optical Pulse Oximeter",
            "Alcohol Prep Pad",
            "Lint-free Dry Wipe",
        ],
        total_estimated_minutes=2,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Sensor Inspection & Optical Cleaning",
                instruction="Clean the internal optical photodiode sensor with an alcohol wipe and allow 10 seconds to dry.",
                equipment_needed=["Optical Pulse Oximeter", "Alcohol Prep Pad"],
                anatomical_focus="Pulse Oximeter Sensor",
                caution_note="Check sensor for dust particles or debris that could scatter infrared beam.",
                timed_seconds=10,
                microgravity_technique="Tether cleaning wipe immediately back into pouch.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Capillary Perfusion Verification & Placement",
                instruction=(
                    "Inspect the astronaut's index or middle finger. Ensure warm peripheral circulation. "
                    "Slide finger fully into the spring clip with sensor pad resting over the nail bed."
                ),
                equipment_needed=["Optical Pulse Oximeter"],
                anatomical_focus="Index or Middle Digit Nailbed",
                caution_note="Cold hands or dark fingernail polish can degrade optical plethysmogram signal.",
                timed_seconds=None,
                microgravity_technique="Astronaut should hold arm relaxed across chest at heart level to minimize motion artifact.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Plethysmograph Waveform Stabilization",
                instruction=(
                    "Remain completely motionless and breathe normally for 30 seconds while the unit establishes a pulse waveform. "
                    "Ensure Perfusion Index (PI) exceeds 1.0%."
                ),
                equipment_needed=["Optical Pulse Oximeter"],
                anatomical_focus="Digital Arterial Bed",
                caution_note="Do not speak or move digits during waveform calibration.",
                timed_seconds=30,
                microgravity_technique="Avoid tensing shoulder muscles while suspended in microgravity.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Reading Logging & Cross-Validation",
                instruction="Record steady-state SpO2 percentage, pulse rate, and respiratory rate.",
                equipment_needed=["Optical Pulse Oximeter"],
                anatomical_focus="Systemic Circulation",
                caution_note="Values below 95% require immediate environmental CO2 scrubber and O2 partial pressure inspection.",
                timed_seconds=None,
                microgravity_technique="Speak values aloud to AI Assistant for hands-free draft population.",
            ),
        ],
    ),
    "orthostatic_stand_test": VitalGuidanceResponse(
        vital_type="orthostatic_stand_test",
        display_title="3-Minute Orthostatic Stand Test (Autonomic Assessment)",
        description=(
            "Evaluates autonomic cardiovascular control, baroreceptor sensitivity, and postural orthostatic tachycardia "
            "syndrome (POTS) induced by microgravity cephalic fluid redistributions."
        ),
        target_hazard="CARDIOVASCULAR",
        nominal_range_label="Delta HR < 30 bpm, Delta SBP < 20 mmHg",
        equipment_list=[
            "Automated Upper Arm Blood Pressure Cuff",
            "Continuous Heart Rate Monitor / ECG Patch",
            "Standard Mission Timer",
            "Foot Restraint Platform",
        ],
        total_estimated_minutes=9,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Supine / Seated Rest Stabilization",
                instruction="Rest quietly in a supine or seated neutral position for 5 minutes with minimal body movement.",
                equipment_needed=["Foot Restraint Platform", "Standard Mission Timer"],
                anatomical_focus="Whole Body Resting State",
                caution_note="Do not consume caffeine or perform strenuous exercise in the 30 minutes preceding the test.",
                timed_seconds=300,
                microgravity_technique="Use torso strap to remain passively stationary in neutral zero-g posture.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Baseline Resting Vitals Collection",
                instruction="Measure and record baseline resting blood pressure (SBP/DBP) and resting heart rate (HR).",
                equipment_needed=["Automated Upper Arm Blood Pressure Cuff", "Continuous Heart Rate Monitor"],
                anatomical_focus="Brachial Artery",
                caution_note="Keep arm at heart level during the inflation cycle.",
                timed_seconds=None,
                microgravity_technique="Support forearm against chest to prevent involuntary arm floating.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Active Stand Transition",
                instruction="Smoothly transition to a standing upright posture with feet secured in foot loops. Do not lock knees.",
                equipment_needed=["Foot Restraint Platform"],
                anatomical_focus="Postural Transition",
                caution_note="Report any immediate lightheadedness, tunnel vision, or dizziness.",
                timed_seconds=None,
                microgravity_technique="Maintain gentle quadriceps muscle tone without locking joints.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Standing Equilibrium Wait",
                instruction="Remain standing quietly for 3 minutes. Breathe normally and avoid shifting foot placement.",
                equipment_needed=["Standard Mission Timer"],
                anatomical_focus="Systemic Autonomic Reflexes",
                caution_note="Abort test immediately if presyncope symptoms occur.",
                timed_seconds=180,
                microgravity_technique="Keep hands relaxed by sides; use visual station references to stabilize inner ear vestibule.",
            ),
            MeasurementGuidanceStep(
                step_number=5,
                title="Standing Vitals & Delta Computation",
                instruction=(
                    "Record standing blood pressure and standing heart rate. Compute delta HR (standing - supine) "
                    "and delta SBP (supine - standing)."
                ),
                equipment_needed=["Automated Upper Arm Blood Pressure Cuff"],
                anatomical_focus="Brachial Artery",
                caution_note="A heart rate surge >= 30 bpm or SBP drop >= 20 mmHg indicates significant deconditioning.",
                timed_seconds=None,
                microgravity_technique="Keep arm strictly at mid-sternum level during standing inflation.",
            ),
        ],
    ),
    "joint_ultrasound_rom": VitalGuidanceResponse(
        vital_type="joint_ultrasound_rom",
        display_title="Point-of-Care Ultrasound (POCUS) & Joint Mobility",
        description=(
            "Focused ultrasound and active range-of-motion assessment for joint capsular effusion, "
            "tissue trauma, and sub-clinical decompression sickness (DCS) gas bubble tracking."
        ),
        target_hazard="ALTERED_GRAVITY",
        nominal_range_label="ROM >= 90% contralateral, No anechoic effusion or microbubbles",
        equipment_list=[
            "Handheld Linear POCUS Transducer (10-15 MHz)",
            "Acoustic Ultrasound Gel Packet",
            "Goniometer / Joint Motion Tracker",
            "Lint-free Dry Towel",
        ],
        total_estimated_minutes=5,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="POCUS Transducer Prep & Bubble-Free Gel",
                instruction=(
                    "Power on the ultrasound console and select Musculoskeletal preset. "
                    "Apply a 1 cm bead of acoustic gel directly to the probe lens without entraining air bubbles."
                ),
                equipment_needed=["Handheld Linear POCUS Transducer", "Acoustic Ultrasound Gel Packet"],
                anatomical_focus="Ultrasound Probe Face",
                caution_note="Micro-bubbles in microgravity floating gel create severe acoustic shadowing artifacts.",
                timed_seconds=None,
                microgravity_technique="Express gel slowly with nozzle tip touching probe to avoid droplet detachment.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Capsular Longitudinal Scanning",
                instruction=(
                    "Place probe in longitudinal orientation across the anterior joint capsule (knee suprapatellar bursa or shoulder joint). "
                    "Scan for anechoic (black) fluid collections or hyperechoic microbubbles."
                ),
                equipment_needed=["Handheld Linear POCUS Transducer"],
                anatomical_focus="Target Joint Capsule",
                caution_note="Excessive transducer pressure will displace fluid and obscure joint effusion.",
                timed_seconds=None,
                microgravity_technique="Anchor scanning hand's fifth digit on astronaut's bony landmark for depth control.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Active Range-of-Motion (ROM) Flexion/Extension",
                instruction=(
                    "Ask the astronaut to actively flex and extend the affected joint through full range. "
                    "Record maximum arc angle and calculate percentage compared to contralateral nominal."
                ),
                equipment_needed=["Goniometer / Joint Motion Tracker"],
                anatomical_focus="Active Joint Articulation",
                caution_note="Do not force joint past point of sharp pain or mechanical locking.",
                timed_seconds=None,
                microgravity_technique="Ensure limb moves in plane unobstructed by cabin rack lockers.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Gel Wipe-down & Probe Storage",
                instruction="Thoroughly wipe acoustic gel from skin and probe with dry lint-free towel and stow probe securely.",
                equipment_needed=["Lint-free Dry Towel"],
                anatomical_focus="Skin & Transducer",
                caution_note="Never leave residual gel on transducer casing in microgravity.",
                timed_seconds=None,
                microgravity_technique="Roll used wipes into sealed disposal pouch immediately.",
            ),
        ],
    ),
    "blood_pressure": VitalGuidanceResponse(
        vital_type="blood_pressure",
        display_title="Upper Arm Brachial Blood Pressure",
        description=(
            "Standard automated oscillometric blood pressure monitoring adjusted for microgravity "
            "cephalic fluid redistribution and absence of hydrostatic arterial column."
        ),
        target_hazard="CARDIOVASCULAR",
        nominal_range_label="Systolic: 90 - 120 mmHg, Diastolic: 60 - 80 mmHg",
        equipment_list=[
            "Automated Digital Blood Pressure Monitor",
            "Contoured Brachial Upper Arm Cuff",
        ],
        total_estimated_minutes=3,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Cuff Placement & Sizing",
                instruction=(
                    "Wrap the cuff snugly around bare upper arm, 2 to 3 cm above the antecubital fossa. "
                    "Ensure the artery index marker aligns over the brachial artery."
                ),
                equipment_needed=["Contoured Brachial Upper Arm Cuff"],
                anatomical_focus="Upper Arm / Brachial Artery",
                caution_note="Loose cuff fit will overestimate systolic pressure significantly.",
                timed_seconds=None,
                microgravity_technique="Keep astronaut anchored in neutral posture with forearm relaxed.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Heart-Level Arm Stabilization",
                instruction=(
                    "Position the cuffed arm so the center of the bladder is at mid-sternum (heart level). "
                    "Rest quietly for 60 seconds prior to inflation."
                ),
                equipment_needed=["Automated Digital Blood Pressure Monitor"],
                anatomical_focus="Heart-Level Position",
                caution_note="In microgravity, arm position below heart level creates hydrostatic artifact.",
                timed_seconds=60,
                microgravity_technique="Tuck hand lightly across chest to maintain passive heart-level support.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Oscillometric Cycle Initiation",
                instruction=(
                    "Press the Start button on the monitor. Remain silent and relaxed through cuff inflation and deflation."
                ),
                equipment_needed=["Automated Digital Blood Pressure Monitor"],
                anatomical_focus="Brachial Artery",
                caution_note="Do not speak or flex fingers during automated cycle.",
                timed_seconds=45,
                microgravity_technique="Breathe slowly at regular tidal volume.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Telemetry Verification",
                instruction="Confirm systolic, diastolic, and pulse rate readings on screen and verify values are logged.",
                equipment_needed=["Automated Digital Blood Pressure Monitor"],
                anatomical_focus="Systemic Vitals",
                caution_note="If reading is >= 140/90 mmHg, repeat after 5 minutes of quiet rest.",
                timed_seconds=None,
                microgravity_technique="Speak reading aloud to AI Assistant for voice confirmation.",
            ),
        ],
    ),
    "heart_rate": VitalGuidanceResponse(
        vital_type="heart_rate",
        display_title="Resting Heart Rate & Pulse Regularity",
        description="Continuous resting cardiovascular rate, rhythm analysis, and ectopic beat detection.",
        target_hazard="CARDIOVASCULAR",
        nominal_range_label="50 - 85 bpm (Resting)",
        equipment_list=[
            "Telemetry Chest Strap or Optical Wrist Sensor",
            "Alcohol Wipe",
        ],
        total_estimated_minutes=2,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Sensor Application & Skin Contact",
                instruction=(
                    "Moisten chest strap conductive electrodes or secure optical wrist sensor snugly "
                    "1 fingerbreadth proximal to the ulnar styloid."
                ),
                equipment_needed=["Telemetry Chest Strap or Optical Wrist Sensor"],
                anatomical_focus="Precordium or Wrist",
                caution_note="Poor electrode skin contact introduces electrical 60Hz cabin noise.",
                timed_seconds=None,
                microgravity_technique="Ensure strap is snug enough not to shift during weightless floating.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Resting Stabilization Period",
                instruction="Anchor quietly in neutral posture for 60 seconds without talking or moving extremities.",
                equipment_needed=["Telemetry Chest Strap or Optical Wrist Sensor"],
                anatomical_focus="Cardiovascular System",
                caution_note="Recent isometric exertion elevates heart rate above true basal resting rate.",
                timed_seconds=60,
                microgravity_technique="Keep eyes closed and breathe at calm resting cadence.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Rate & Rhythm Verification",
                instruction="Record stable beats per minute and verify sinus rhythm without irregular dropped beats.",
                equipment_needed=["Telemetry Chest Strap or Optical Wrist Sensor"],
                anatomical_focus="Sinus Node Rhythm",
                caution_note="Persistent resting rates > 100 bpm require hydration check and flight surgeon notification.",
                timed_seconds=None,
                microgravity_technique="Log value directly into Health Assessment.",
            ),
        ],
    ),
    "body_temperature": VitalGuidanceResponse(
        vital_type="body_temperature",
        display_title="Core Body Temperature (Tympanic / Temporal)",
        description=(
            "Monitoring core thermal regulation, screening for microgravity space fever (exercise thermoregulation shift), "
            "and febrile infectious conditions in closed habitats."
        ),
        target_hazard="HOSTILE_CLOSED_ENVIRONMENT",
        nominal_range_label="36.5°C - 37.5°C (97.7°F - 99.5°F)",
        equipment_list=[
            "Infrared Tympanic Thermometer",
            "Single-Use Disposable Probe Covers",
            "Alcohol Wipe",
        ],
        total_estimated_minutes=2,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Probe Cover Application",
                instruction=(
                    "Clean exterior probe housing with alcohol wipe. Snap a clean single-use disposable "
                    "probe cover onto the sensor tip without touching the optical lens."
                ),
                equipment_needed=["Infrared Tympanic Thermometer", "Single-Use Disposable Probe Covers"],
                anatomical_focus="Thermometer Lens",
                caution_note="Never measure without probe cover; earwax deposits permanently bias IR sensor.",
                timed_seconds=None,
                microgravity_technique="Keep box of covers clamped to wall rack.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Ear Canal Alignment & Seal",
                instruction=(
                    "Gently pull the pinna upward and backward to straighten the external auditory canal. "
                    "Insert probe tip snugly into the ear canal aimed towards the opposite temple."
                ),
                equipment_needed=["Infrared Tympanic Thermometer"],
                anatomical_focus="External Auditory Canal / Tympanic Membrane",
                caution_note="Ensure full acoustic seal around probe tip to prevent ambient cabin air ingress.",
                timed_seconds=None,
                microgravity_technique="Anchor contralateral hand on wall rail for head stability.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Measurement Actuation & Cover Ejection",
                instruction=(
                    "Press the activation button until confirmation beep sounds. Read temperature in Celsius. "
                    "Press the cover eject button directly into disposal pouch."
                ),
                equipment_needed=["Infrared Tympanic Thermometer"],
                anatomical_focus="Tympanic Membrane",
                caution_note="Readings > 38.0°C indicate febrile state requiring diagnostic blood panel.",
                timed_seconds=3,
                microgravity_technique="Eject directly into bag opening to prevent floating plastic shroud.",
            ),
        ],
    ),
    "blood_glucose": VitalGuidanceResponse(
        vital_type="blood_glucose",
        display_title="Capillary Blood Glucose Assessment",
        description=(
            "Point-of-care capillary glucose monitoring to evaluate insulin sensitivity, caloric intake, "
            "and metabolic adaptation to microgravity."
        ),
        target_hazard="METABOLIC_HEALTH",
        nominal_range_label="Fasting: 70 - 100 mg/dL, Post-prandial: < 140 mg/dL",
        equipment_list=[
            "Microgravity-Qualified Blood Glucose Meter",
            "Glucose Test Strips (Desiccant vial)",
            "Spring-Loaded Safety Lancet",
            "Alcohol Prep Swab",
            "Dry Gauze Pad",
            "Biohazard Containment Sharps Pouch",
        ],
        total_estimated_minutes=4,
        steps=[
            MeasurementGuidanceStep(
                step_number=1,
                title="Site Sanitation & Strip Insertion",
                instruction=(
                    "Clean lateral aspect of third or fourth digit with alcohol swab and allow to air dry completely. "
                    "Insert test strip into meter to power on the system."
                ),
                equipment_needed=["Alcohol Prep Swab", "Glucose Test Strips", "Blood Glucose Meter"],
                anatomical_focus="Lateral Fingertip",
                caution_note="Wet alcohol dilutes capillary sample and alters electrochemical reading.",
                timed_seconds=15,
                microgravity_technique="Close strip vial immediately to prevent atmospheric humidity exposure.",
            ),
            MeasurementGuidanceStep(
                step_number=2,
                title="Capillary Lancing & Microgravity Blood Containment",
                instruction=(
                    "Place safety lancet firmly against lateral digit pad and trigger. "
                    "Immediately wipe away the first small drop with dry gauze to eliminate tissue thromboplastin."
                ),
                equipment_needed=["Spring-Loaded Safety Lancet", "Dry Gauze Pad"],
                anatomical_focus="Capillary Puncture Site",
                caution_note="Do not allow free-floating blood droplets to detach into cabin air.",
                timed_seconds=None,
                microgravity_technique="Keep dry gauze adjacent to finger puncture to catch any detached micro-droplet.",
            ),
            MeasurementGuidanceStep(
                step_number=3,
                title="Capillary Channel Sample Application",
                instruction=(
                    "Gently express a second 0.6 uL round droplet. Touch the tip of the test strip capillary channel "
                    "to the droplet edge until confirmation beep indicates fill."
                ),
                equipment_needed=["Blood Glucose Meter"],
                anatomical_focus="Blood Droplet & Test Strip Tip",
                caution_note="Do not smear blood onto top of strip; allow capillary action to draw fluid inward.",
                timed_seconds=5,
                microgravity_technique="Bring test strip to finger, keeping finger stabilized on table surface.",
            ),
            MeasurementGuidanceStep(
                step_number=4,
                title="Hemostasis & Biohazard Sharps Containment",
                instruction=(
                    "Apply firm pressure with gauze to puncture site until hemostasis is complete. "
                    "Dispose of lancet and test strip directly into biohazard sharps container."
                ),
                equipment_needed=["Dry Gauze Pad", "Biohazard Containment Sharps Pouch"],
                anatomical_focus="Puncture Site",
                caution_note="Confirm zero blood seepage before releasing digit into open environment.",
                timed_seconds=30,
                microgravity_technique="Secure adhesive bandage over puncture site.",
            ),
        ],
    ),
}

# Aliases dictionary for user/client convenience
_ALIASES = {
    "iop": "tonometry_iop",
    "tonometry": "tonometry_iop",
    "ocular": "tonometry_iop",
    "spo2": "pulse_oximetry_spo2",
    "pulse_ox": "pulse_oximetry_spo2",
    "pulse_oximetry": "pulse_oximetry_spo2",
    "oxygen": "pulse_oximetry_spo2",
    "orthostatic": "orthostatic_stand_test",
    "stand_test": "orthostatic_stand_test",
    "pots": "orthostatic_stand_test",
    "joint": "joint_ultrasound_rom",
    "pocus": "joint_ultrasound_rom",
    "ultrasound": "joint_ultrasound_rom",
    "rom": "joint_ultrasound_rom",
    "bp": "blood_pressure",
    "hr": "heart_rate",
    "temp": "body_temperature",
    "temperature": "body_temperature",
    "glucose": "blood_glucose",
    "blood_sugar": "blood_glucose",
}


def get_guidance_for_vital(vital_type: str) -> Optional[VitalGuidanceResponse]:
    normalized = vital_type.lower().strip()
    canonical = _ALIASES.get(normalized, normalized)
    return _GUIDANCE_CATALOG.get(canonical)


def list_all_guidance() -> List[VitalGuidanceResponse]:
    return list(_GUIDANCE_CATALOG.values())
