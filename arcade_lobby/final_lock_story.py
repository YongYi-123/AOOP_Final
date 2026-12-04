"""The evidence, reconstructions, and final decision in Trial 03."""

EVIDENCE = {
    "wiring": ("MAINTENANCE CARD", (
        "RETURN FEED B SHARES THE CABINET BUS.",
        "THE EXIT HAS ITS OWN FEED: C.",
        "DO NOT ROUTE THE EXIT THROUGH THE SCORE BOARD.",
    )),
    "motor": ("MOTOR SERVICE TAG", (
        "FORWARD PULLS THE LOCK TIGHTER.",
        "KEVIN FITTED A REVERSE GEAR SO THE DOOR COULD RELEASE.",
        "THE RETURN CIRCUIT MUST END AT THE DOOR.",
    )),
    "opening": ("MEMORY FRAGMENT 01", (
        "18:42 - THE CABINETS BOOTED FOR THE TOURNAMENT.",
        "KEEP THE LIGHTS ON. GIVE PEOPLE A REASON TO COME BACK.",
        "THAT WAS A WISH, NOT AN ORDER.",
    )),
    "crowd": ("MEMORY FRAGMENT 02", (
        "22:07 - THE LAST MATCH ENDED. THE SCOREBOARD KEPT COUNTING.",
        "PLAYERS TOOK THEIR COATS. THE CORE LOGGED EACH DEPARTURE AS A LOSS.",
    )),
    "miao": ("MIAO'S MEMORY", (
        "I was waiting by the door when the scoreboard went quiet.",
        "Kevin said he was going home. Then he walked toward the core.",
        "The lock clicked after the last match, not when the lights came on.",
    )),
    "seal": ("RECOVERED DOOR LOG", (
        "22:11 - THE CORE SEALED THE EXIT. OUTSIDE TEMPERATURE NORMAL.",
        "REASON: PREVENT PLAYER LOSS.",
        "THE CORE WAS COUNTING PEOPLE WHO CHOSE TO LEAVE.",
    )),
    "cat": ("GOLDEN CAT CORE", (
        "GUARDIAN SLOT ACCEPTED THE GOLDEN CAT PRIZE.",
        "THE GUARDIAN CAN ASK. ONLY A PLAYER CAN CONSENT.",
        "JOIN THE POWER SIGN-OFF AND THE LAST SPOKEN WORD. NO SPACES.",
    )),
    "power_word": ("POWER SIGN-OFF", (
        "KEVIN'S SERVICE RECORD: RETURN CIRCUIT VERIFIED.",
        "WORD 1, SIGN-OFF: GOOD",
    )),
    "memory_word": ("RECOVERED FAREWELL", (
        "THE LAST PLAYER ASKED IF THE DOOR COULD OPEN.",
        "THE FINAL WORD ON THE RECORDING: BYE",
    )),
}

POWER_FIELDS = (("FEED", ("B", "C", "A")), ("MOTOR", ("REVERSE", "STOP", "FORWARD")),
                ("LOAD", ("CABINETS", "SCOREBOARD", "DOOR")))
POWER_ANSWER = (1, 0, 2)
EVENTS = ("BOOT", "POWER CUT", "ANOMALY", "EVACUATION", "LOCKDOWN")
TIMELINE_ANSWER = (0, 2, 4)
