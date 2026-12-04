"""Evidence and event times for the night of the final match."""

EVIDENCE = {
    "score": ("SCOREKEEPER'S SLIP", (
        "THE LAST MATCH WAS OVER. THE PLAYERS WERE STILL TAKING PICTURES.",
        "I CLEARED THE BRACKET FOR TOMORROW. THAT SENT ROSTER EMPTY TO CORE.",
    )),
    "camera": ("CAMERA SERVICE NOTE", (
        "THE FOYER CAMERA CLOCK WAS RESET AFTER A BATTERY CHANGE.",
        "THE STAGE AND FOYER CAMERAS BOTH SEE THE WINNER'S PHOTO FLASH.",
        "MATCH THAT FLASH BEFORE COMPARING THE OTHER EVENTS.",
    )),
    "wiring": ("EMERGENCY WIRING DIAGRAM", (
        "HOUSE POWER BOOTS THE CORE. THE SCORE BUS DIES WITH THE BRACKET.",
        "THE EMERGENCY BATTERY CAN FEED THE EXIT LAMPS AND RELEASE MOTOR.",
        "USE THE ISOLATED LOOP TO KEEP THE CORE OUT OF THE RELAY.",
    )),
    "motor": ("MOTOR SERVICE TAG", (
        "FORWARD TIGHTENS THE SHUTTER. REVERSE LIFTS IT.",
        "KEVIN LEFT A REVERSE GEAR SOCKET ON THE MANUAL RELEASE.",
    )),
    "miao": ("MIAO'S MEMORY", (
        "Someone waved goodbye. I thought they were waiting for a friend.",
        "But they pulled on the handle twice. No one had gone out yet.",
    )),
    "trace": ("SYNCED SERVICE TRACE", (
        "ROSTER EMPTY. OCCUPANCY STILL NONZERO.",
        "CORE ISSUED HOLD EXIT. THE LOCAL RELEASE LEVER WAS STILL NEUTRAL.",
    )),
}

# Each camera keeps its own ticks. The flash is the shared time reference.
STAGE_FLASH = 2
FOYER_FLASH = 5
STAGE_CLEAR = 4
FOYER_LATCH = 9
CAUSES = ("ROSTER CLEARED", "PLAYERS EXITED", "HOUSE POWER FAILED")
OPERATORS = ("REFEREE", "CORE", "MIAO")
ROUTES = (
    ("SUPPLY", ("HOUSE", "BATTERY", "SCORE BUS")),
    ("CONTROL", ("CORE LINK", "ISOLATED")),
    ("MOTOR", ("FORWARD", "REVERSE")),
)
