"""
Small offline knowledge base so the assistant produces useful, structured
diagnoses even with no OPENAI_API_KEY / Ollama configured. Matching is a
simple keyword-overlap score, good enough for a demo and as a safety-net
fallback if the AI backend errors out or times out.
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class Entry:
    equipment_type: str
    keywords: List[str]
    summary: str
    possible_causes: List[str]
    troubleshooting_steps: List[str]
    safety_warnings: List[str]
    required_tools: List[str]
    spare_parts: List[str]
    estimated_repair_time: str
    base_confidence: int = 78


ENTRIES: List[Entry] = [
    Entry(
        equipment_type="UPS (Uninterruptible Power Supply)",
        keywords=["ups", "beep", "beeping", "chirp", "alarm", "battery backup"],
        summary="Intermittent beeping on a UPS almost always signals a battery or load-sensing fault rather than the UPS logic board itself.",
        possible_causes=[
            "Battery nearing end of life / failing internal cells",
            "Output overloaded beyond rated VA/Watts",
            "Charger circuit not fully charging the battery",
            "Loose or corroded battery terminal connections",
            "Utility input power is unstable, causing frequent transfers",
        ],
        troubleshooting_steps=[
            "Disconnect non-critical loads from the UPS output.",
            "Let the UPS run on mains for 4-8 hours to attempt a full charge.",
            "Measure battery voltage directly with a multimeter (compare to nameplate rating).",
            "Check the battery manufacture date sticker; replace if older than 3-5 years.",
            "Inspect and clean battery terminal connections.",
            "Run the UPS self-test (usually a button combo) and read the fault code, if any.",
            "If beeping persists on a healthy, lightly-loaded battery, test the charger output voltage.",
        ],
        safety_warnings=[
            "UPS batteries can deliver very high short-circuit current — remove rings/watches and use insulated tools.",
            "Do not open the battery compartment while the unit is connected to mains and a load.",
            "Sealed lead-acid batteries can vent hydrogen gas; keep away from open flame/sparks.",
            "Let capacitors discharge before opening the enclosure; treat internal terminals as live.",
        ],
        required_tools=["Digital multimeter", "Insulated screwdriver set", "Battery load tester (optional)"],
        spare_parts=["Replacement SLA/VRLA battery pack (matching Ah/voltage rating)", "Terminal connectors/fuses"],
        estimated_repair_time="20-45 minutes for battery swap; 1-2 hours if charger board diagnosis is needed",
        base_confidence=87,
    ),
    Entry(
        equipment_type="Induction Motor",
        keywords=["motor", "humming", "hum", "overheat", "overheating", "trip", "vibration", "won't start", "not starting", "smoke", "smell"],
        summary="A motor that hums but won't turn, or trips/overheats under load, usually points to a winding, bearing, or single-phasing problem.",
        possible_causes=[
            "One phase missing (single-phasing) on a 3-phase motor",
            "Winding insulation breakdown / partial short",
            "Worn or dry bearings causing excess friction and heat",
            "Mechanical binding or overload on the driven load",
            "Capacitor failure (on single-phase capacitor-start/run motors)",
        ],
        troubleshooting_steps=[
            "Lock out / tag out and isolate the motor before touching any wiring.",
            "Check all three incoming phases with a multimeter for correct, balanced voltage.",
            "Measure winding resistance phase-to-phase; large imbalance indicates winding damage.",
            "Megger the windings to ground to check insulation resistance.",
            "Spin the shaft by hand (de-energized) to feel for bearing roughness or binding.",
            "Inspect the run/start capacitor if fitted, and replace if bulging or out of tolerance.",
            "Check driven load (pump, fan, belt) is not jammed or over-torqued.",
        ],
        safety_warnings=[
            "Always lock out/tag out before opening terminal boxes — motors can be remotely started.",
            "Allow the motor to cool before touching the frame; overheated motors can cause burns.",
            "Discharge run capacitors before handling; they retain a charge after power-off.",
            "Verify zero energy state with a meter, don't rely on the disconnect position alone.",
        ],
        required_tools=["Clamp meter", "Insulation resistance tester (megger)", "Digital multimeter", "Basic hand tool set"],
        spare_parts=["Run/start capacitor", "Bearings (matching size)", "Motor overload/thermal relay"],
        estimated_repair_time="30-60 minutes for electrical checks; 2-4 hours if bearing or rewind work is needed",
        base_confidence=80,
    ),
    Entry(
        equipment_type="Circuit Breaker / MCB",
        keywords=["breaker", "mcb", "mccb", "trip", "tripping", "won't reset", "wont reset", "won't stay on"],
        summary="A breaker that trips repeatedly is protecting the circuit from a real overcurrent, ground fault, or is itself worn — the goal is to find which.",
        possible_causes=[
            "Downstream short circuit or ground fault",
            "Connected load exceeds the breaker's rated current",
            "Breaker mechanism worn/weak and tripping below its rated curve",
            "Loose connection generating localized heating at the breaker terminal",
            "Nuisance tripping from inrush current (motors, transformers) on a standard curve breaker",
        ],
        troubleshooting_steps=[
            "De-energize and isolate the circuit before inspecting.",
            "Disconnect all downstream loads, then try resetting the breaker unloaded.",
            "If it holds unloaded, reconnect loads one at a time to find the offending circuit.",
            "If it trips even unloaded, test insulation resistance of the feeder cable.",
            "Check torque on the breaker's line/load terminals — re-torque to spec.",
            "Compare actual load current (clamp meter) against the breaker's rated current.",
            "Consider a C or D-curve breaker if nuisance tripping is from motor/transformer inrush.",
        ],
        safety_warnings=[
            "Never bypass or oversize a breaker to 'stop the tripping' — this defeats the protection it provides.",
            "Treat the panel as energized until verified otherwise with a proven meter (test-before-touch-test).",
            "Arc-flash risk exists when working in live panels; use appropriate PPE per your site's arc-flash study.",
            "A breaker that feels hot to the touch or shows discoloration should be replaced, not just reset.",
        ],
        required_tools=["Clamp meter", "Insulation resistance tester", "Torque screwdriver", "Non-contact voltage tester"],
        spare_parts=["Replacement breaker (matched trip curve/rating)", "Terminal lugs"],
        estimated_repair_time="15-30 minutes if a load fault is found; longer if cable insulation testing is required",
        base_confidence=82,
    ),
    Entry(
        equipment_type="Transformer",
        keywords=["transformer", "buzzing", "buzz", "oil leak", "overheat", "overheating"],
        summary="Transformer buzzing louder than usual, overheating, or oil leakage points to core/winding stress or a cooling problem.",
        possible_causes=[
            "Overload beyond nameplate kVA rating",
            "Loose core laminations increasing magnetostriction noise",
            "Blocked or degraded cooling (fans, radiators, oil level)",
            "Winding insulation degradation from age or moisture",
            "Loose bus/cable connections causing localized heating",
        ],
        troubleshooting_steps=[
            "Verify load current on each phase against the transformer's rated current.",
            "Check oil level and clarity (for oil-filled units) and look for signs of leaks.",
            "Confirm cooling fans (if fitted) are running and radiators aren't blocked.",
            "Use an infrared thermal camera or spot thermometer on bushings/connections.",
            "Have windings tested (insulation resistance / oil dielectric test) by a qualified test team.",
        ],
        safety_warnings=[
            "High-voltage equipment — only qualified personnel with correct PPE and permits should work on it.",
            "Follow lockout/tagout and site switching procedures before any hands-on inspection.",
            "Oil-filled transformers can be a fire hazard; keep ignition sources away from leaks.",
            "Allow the unit to cool and be confirmed de-energized before close inspection.",
        ],
        required_tools=["Infrared thermal camera", "Clamp meter", "Oil dielectric test kit (if oil-filled)"],
        spare_parts=["Cooling fan assembly", "Gaskets/seals", "Bushings"],
        estimated_repair_time="Varies widely — 1 hour for a visual/thermal survey; days for winding or oil work",
        base_confidence=74,
    ),
    Entry(
        equipment_type="Contactor / Relay",
        keywords=["contactor", "relay", "chatter", "chattering", "buzzing", "clicking", "not engaging"],
        summary="A chattering or buzzing contactor is usually a coil voltage or mechanical wear issue rather than a wiring fault downstream.",
        possible_causes=[
            "Coil voltage too low (undervoltage) or fluctuating",
            "Worn or pitted contacts increasing resistance",
            "Mechanical binding in the armature/mechanism",
            "Loose coil wiring connections",
            "Wrong replacement coil voltage rating installed previously",
        ],
        troubleshooting_steps=[
            "Measure coil voltage while energized and compare to its rated voltage.",
            "Inspect main contacts for pitting, burning, or misalignment.",
            "Check that the armature moves freely with the contactor de-energized.",
            "Verify all coil terminal connections are tight.",
            "Confirm the coil's voltage rating matches the control circuit supply.",
        ],
        safety_warnings=[
            "Isolate and verify zero energy state before touching contacts or wiring.",
            "Contacts can carry high inrush current — avoid touching during operation.",
            "Replace, don't file/sand, badly pitted contacts on safety-critical circuits.",
        ],
        required_tools=["Digital multimeter", "Screwdriver set", "Contact cleaner (electrical-rated)"],
        spare_parts=["Replacement coil", "Contact kit", "Contactor assembly"],
        estimated_repair_time="15-30 minutes for coil/contact swap",
        base_confidence=79,
    ),
]

DEFAULT_ENTRY = Entry(
    equipment_type="General Electrical Equipment",
    keywords=[],
    summary="No close match was found in the offline knowledge base for this description. Here is a general first-response checklist; connect an AI backend (OpenAI or Ollama) for a tailored diagnosis.",
    possible_causes=[
        "Loose or corroded electrical connections",
        "Component wear/end-of-life failure",
        "Overload or out-of-spec operating conditions",
        "Control/logic fault (settings, sensors, firmware)",
    ],
    troubleshooting_steps=[
        "Record the exact symptom, when it started, and any error codes/lights.",
        "Isolate and lock out the equipment before any hands-on inspection.",
        "Visually inspect for burning smell, discoloration, loose terminals, or damage.",
        "Check supply voltage and load current against nameplate ratings.",
        "Consult the equipment's manual for the specific fault/error code, if any.",
    ],
    safety_warnings=[
        "Always de-energize and verify zero energy state before opening enclosures.",
        "Use appropriate PPE for the voltage class of the equipment.",
        "If unsure, escalate to a qualified electrician rather than guessing.",
    ],
    required_tools=["Digital multimeter", "Non-contact voltage tester", "Basic hand tool set"],
    spare_parts=["Depends on findings — identify the failed component before ordering parts"],
    estimated_repair_time="Varies — start with a 15-30 minute diagnostic pass",
    base_confidence=45,
)


def match(description: str, equipment_type_hint: str | None = None) -> tuple[Entry, int]:
    """Very small keyword-overlap matcher. Returns (entry, confidence 0-100)."""
    text = f"{equipment_type_hint or ''} {description}".lower()
    best_entry = DEFAULT_ENTRY
    best_score = 0
    for entry in ENTRIES:
        score = sum(1 for kw in entry.keywords if kw in text)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_score == 0:
        return DEFAULT_ENTRY, DEFAULT_ENTRY.base_confidence

    confidence = min(96, best_entry.base_confidence + min(best_score - 1, 3) * 3)
    return best_entry, confidence
