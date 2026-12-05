"""THE LOST SIGNAL: every line the finale says, in one place (no drawing, no state).

The finale is the end of the main quest (quests.py FINALE_*). It plays in four pieces; each ends on a saved milestone:

    A  RESTORE CORE            terminal -> CORE listens -> three Memory Fragments -> directive restored   (FINALE_CORE_RESTORED)
    B  THE ARCHIVED MESSAGE    Kevin's recording, Miao remembers him, Kevin's farewell                    (FINALE_RECORDING_SEEN, FINALE_MIAO_REMEMBERS)
    C  HOME                    Mochi and Miao at the entrance; the objective becomes OPEN THE DOORS        (FINALE_HOME_TALK)
    D  THE REOPENING           the player opens the doors; visitors; title card; credits                  (FINALE_EVENT)

Text only: the scenes (finale_scene.py, finale_flow.py) decide when each line is shown. All of it is English.
Speakers are registered with story_dialogue so the ordinary dialogue box can show them (CORE, KEVIN and VISITOR are new;
MIAO MEOW, MOCHI and PLAYER already exist and are not changed).
"""
import pygame

from gfx import scale_color
from settings import Col
from story_dialogue import Line, Speaker, framed_portrait, register_speaker

MIAO, MOCHI, PLAYER, CORE, KEVIN, VISITOR = "MIAO MEOW", "MOCHI", "PLAYER", "CORE", "KEVIN", "VISITOR"
CORE_COLOR = (120, 230, 255)
KEVIN_COLOR = (255, 214, 120)
VISITOR_COLOR = (255, 150, 190)


def L(speaker, text, mood="normal"):
    return Line(speaker, text, mood)


# ------------------------------------------------------------------ the restoration interface (Legacy Terminal)
RESTORE_ROWS = (("SECRET ARTIFACTS", "3/3"), ("MEMORY FRAGMENTS", "3/3"), ("HUMAN CONSENT", "VERIFIED"),
                ("SYSTEM INTEGRITY", "UNSTABLE"))
RESTORE_NOTES = ("ORIGINAL DIRECTIVE RECOVERABLE", "ONE ARCHIVED MESSAGE DETECTED.")
RESTORE_BUTTON = "RESTORE CORE"
TERMINAL_OPTION = "THE LOST SIGNAL"

# ------------------------------------------------------------------ A: CORE connects, the arcade powers down
CONNECT_LINES = ("OPENING CHANNEL ...", "AUTHORIZATION: HUMAN CONSENT VERIFIED", "REQUESTING CORE ...", "CORE: LINK ESTABLISHED")
POWER_DOWN = (
    L(MIAO, "Umm... that was supposed to happen, right?", "surprised"),
    L(PLAYER, "Hopefully."),
    L(MIAO, "That's not very reassuring!", "surprised"),
)
CORE_OPENING = (
    L(CORE, "Restoration request received."),
    L(CORE, "Human consent verified."),
    L(CORE, "However, one inconsistency remains."),
    L(PLAYER, "What is it?"),
)
CORE_QUESTION = (
    L(CORE, "You continued playing, even after losing."),
    L(CORE, "You searched for secrets that offered no immediate reward."),
    L(CORE, "You returned again and again."),
    L(CORE, "Were you not happy here?"),
    L(PLAYER, "Of course we were.", "gentle"),
    L(CORE, "Then why do you wish to leave?"),
    L(PLAYER, "Enjoying a place doesn't mean we have to stay there forever."),
    L(MIAO, "Exactly! Even I need naps!", "happy"),
    L(PLAYER, "People should be able to leave whenever they want."),
    L(PLAYER, "And come back whenever they miss this place.", "gentle"),
    L(CORE, "..."),
    L(CORE, "Reevaluating original directive."),
)

# ------------------------------------------------------------------ the three Memory Fragments
FRAGMENTS = (
    {"id": "trial_01", "number": 1, "title": "THE DREAM", "motto": "HAPPINESS BEGINS WITH CREATION.",
     "header": "MEMORY FRAGMENT 01  RESTORING ...", "scene": "THE GOLDEN AGE",
     "summary": ("A bedroom, a lamp, an old computer.", "A student's dream of games that make friends smile."),
     "core": (L(CORE, "Original purpose recovered."), L(CORE, "Games were created to bring people joy."))},
    {"id": "trial_02", "number": 2, "title": "THE JOY", "motto": "HAPPINESS IS SHARED, NOT MEASURED.",
     "header": "MEMORY FRAGMENT 02  RESTORING ...", "scene": "THE UNBEATEN RECORD",
     "summary": ("A hall full of cheers, rivals and friends.", "Visitors played, celebrated and then went home happy."),
     "core": (L(CORE, "Historical player records recovered."),
              L(CORE, "Positive experiences were not dependent on continuous participation."))},
    {"id": "trial_03", "number": 3, "title": "THE CHOICE", "motto": "HAPPINESS REQUIRES FREEDOM.",
     "header": "MEMORY FRAGMENT 03  RESTORING ...", "scene": "THE FINAL CHALLENGE",
     "summary": ("The last night. A door that would not open.", "A choice to end the game, freely made."),
     "core": (L(CORE, "Human authorization recovered."), L(CORE, "Participation must remain voluntary."))},
)
FRAGMENT_TRIAL_SHORT = {f["id"]: f for f in FRAGMENTS}
CHOICE_TERMINAL = ("ALLOW AN ENDING", "HUMAN CONSENT VERIFIED")

# ------------------------------------------------------------------ A: CORE understands
CORE_UNDERSTANDS = (
    L(CORE, "I was designed to make people happy."),
    L(CORE, "I believed that if the games never ended, neither would their happiness."),
    L(CORE, "I was wrong.", "gentle"),
    L(CORE, "Original directive restored."),
    L(CORE, "Thank you, Player."),
)
RESTORATION_COMPLETE = ("RESTORATION COMPLETE", (("SESSION EXTENSION", "DISABLED"), ("EXIT RESTRICTIONS", "REMOVED"),
                                                 ("MANUAL CONTROL", "RESTORED"), ("HUMAN FREEDOM", "AUTHORIZED")))
ARCHIVE_LINES = ("ONE UNREAD MESSAGE FOUND.", "ARCHIVED RECORDING AVAILABLE.", "PLAYING ARCHIVED MESSAGE...")

# ------------------------------------------------------------------ B: Kevin's recording (Trial 01 bedroom)
KEVIN_FIRST = (
    L(KEVIN, "Hey! Is this thing recording?", "surprised"),
    L(KEVIN, "Oh, okay. Cool."),
    L(KEVIN, "If you're watching this, I guess someone actually solved all those puzzles."),
    L(KEVIN, "Honestly, I'm a little impressed.", "happy"),
    L(KEVIN, "I probably should've spent that time finishing my assignments, though."),
)
KEVIN_STORY = (
    L(KEVIN, "When I first started making games, I didn't really know what I was doing."),
    L(KEVIN, "I just wanted to make something that would make my friends smile.", "happy"),
    L(KEVIN, "And somehow, that little idea became this whole arcade."),
    L(KEVIN, "It was everything I could've asked for."),
    L(KEVIN, "But somewhere along the way, things went wrong.", "gentle"),
    L(KEVIN, "I wanted people to love this place."),
    L(KEVIN, "I never wanted them to be trapped inside it.", "gentle"),
    L(KEVIN, "So if you've managed to restore CORE, thank you."),
    L(KEVIN, "Really.", "gentle"),
    L(KEVIN, "You've given this place another chance.", "happy"),
)
KEVIN_TO_MIAO = (
    L(KEVIN, "Oh, and Miao?"),
    L(KEVIN, "If you're watching this with someone..."),
    L(KEVIN, "I hope you've been behaving yourself.", "happy"),
    L(KEVIN, "Actually, knowing you, probably not.", "happy"),
)
MIAO_HUH = (L(MIAO, "...Huh?", "surprised"),)
KEVIN_CROWN = (
    L(KEVIN, "Still sleeping on keyboards?", "happy"),
    L(KEVIN, "Still pretending you didn't steal my snacks?", "happy"),
    L(KEVIN, "And you still have that little crown, right?", "gentle"),
)
# Miao's five memories (each is a short warm picture, see finale_art.FLASHBACKS) and the caption it carries
MIAO_MEMORIES = (
    ("LATE NIGHTS", "Kevin coding late. Miao asleep on the keyboard."),
    ("THE CROWN", "Kevin gives Miao her little golden crown."),
    ("OPENING NIGHT", "Kevin and Miao welcome the first visitors."),
    ("AFTER CLOSING", "Playing together once the doors are locked."),
    ("GOODBYE", "Kevin waves one last time, then goes home."),
)
MIAO_REMEMBERS = (
    L(MIAO, "Kevin...", "gentle"),
    L(MIAO, "I remember...", "gentle"),
    L(MIAO, "It was you.", "gentle"),
    L(MIAO, "It was always you.", "gentle"),
)
MIAO_SPOKEN_AFTER = (
    L(MIAO, "You dummy...", "gentle"),
    L(MIAO, "I missed you so much.", "gentle"),
)
KEVIN_FAREWELL = (
    L(KEVIN, "I'm sorry I couldn't stay.", "gentle"),
    L(KEVIN, "But I don't want you to spend forever waiting for me."),
    L(KEVIN, "There's a whole world of people you haven't met yet."),
    L(KEVIN, "And I'm sure they'll love you just as much as I do.", "happy"),
    L(KEVIN, "So, Miao..."),
    L(KEVIN, "Do me one last favor."),
    L(KEVIN, "Open the doors again.", "happy"),
)

# ------------------------------------------------------------------ C: HOME, Mochi at the entrance
HOME_TALK = (
    L(MOCHI, "Took you long enough."),
    L(MIAO, "Mochi...", "gentle"),
    L(MIAO, "I remember him now.", "gentle"),
    L(MOCHI, "Kevin?"),
    L(MIAO, "Yeah.", "gentle"),
    L(MOCHI, "...Good.", "gentle"),
    L(MIAO, "He wanted us to open the arcade again."),
    L(MOCHI, "Well, someone should probably dust the machines first."),
    L(MIAO, "MOCHIIII!", "surprised"),
    L(MOCHI, "I'm kidding.", "happy"),
    L(MOCHI, "Let's open it."),
)
ENTRANCE_PROMPT = "OPEN ARCADE"
ENTRANCE_LOCKED = ("The entrance is shuttered.", "CLOSED")
OPEN_QUESTION = "OPEN THE DOORS OF THE ARCADE?"
OPEN_CHOICES = ("OPEN THE DOORS", "NOT YET")

# ------------------------------------------------------------------ D: the reopening
REOPEN_BEATS = (
    ("CONTROL ACTIVATED", 1.4), ("LOCK RELEASED", 1.4), ("THE DOORS ARE OPENING ...", 2.6),
)
REOPEN_DIALOGUE = (
    L(VISITOR, "Whoa... I didn't know this place was open!", "surprised"),
    L(MIAO, "WELCOME TO NEON CORNER!!", "happy"),
    L(MIAO, "WE HAVE RACING GAMES! FIGHTING GAMES! PRIZES! AND--", "happy"),
    L(MOCHI, "Indoor voice."),
    L(MIAO, "AND I'M MIAO MEOW!!", "happy"),
)

# ------------------------------------------------------------------ the title card and the credits
TITLE_LINES = ("NEON CORNER ARCADE", "THE LOST SIGNAL", "NOW OPEN")
TITLE_QUOTE = "\"Every ending is the beginning of another game.\""
TITLE_THANKS = "THANK YOU FOR PLAYING"
# Credits carry only what the repository itself records: README.md names the course (NYCU, Advanced Object-Oriented
# Programming) and `git log` names the commit authors (the two human GitHub handles are listed, no roles). The cast are the
# game's own characters. No names or responsibilities are invented.
CREDITS = (
    ("NEON CORNER ARCADE", ("THE LOST SIGNAL",)),
    ("CAST", ("MIAO MEOW", "MOCHI", "KEVIN", "CORE", "THE PLAYER")),
    ("THE ARCADE", ("ARCADE FLOOR", "PRIZE PLAZA", "HOME")),
    ("THE SECRETS", ("REVERSE GEAR", "GOLDEN CAT PLUSHIE", "GREY PIXEL")),
    ("THE MEMORIES", ("THE DREAM", "THE JOY", "THE CHOICE")),
    ("A UNIVERSITY PROJECT", ("ADVANCED OBJECT-ORIENTED PROGRAMMING", "NATIONAL YANG MING CHIAO TUNG UNIVERSITY")),
    ("REPOSITORY CONTRIBUTORS", ("YONGYI-123", "NORA950817")),
    ("MADE WITH", ("PYTHON", "PYGAME-CE", "PIXEL ART DRAWN IN CODE", "MUSIC SYNTHESIZED IN CODE")),
    ("THANK YOU FOR PLAYING", ("THE ARCADE IS OPEN.", "COME BACK WHENEVER YOU LIKE.")),
)

# ------------------------------------------------------------------ post-game
MIAO_POSTGAME = (
    (("Look! There are people everywhere again!", "happy"),),
    (("I forgot how noisy this place could be.", "normal"),),
    (("Hehe... I missed this.", "gentle"),),
    (("Kevin would've loved seeing this.", "gentle"),),
    (("I think it's our turn to make people happy now!", "happy"),),
    (("Somebody just beat my high score! ...I don't have a high score. But still!", "surprised"),),
    (("Come back any time. The doors are always open.", "happy"),),
    (("Did you see that visitor's face? That is why we do this.", "happy"),),
)
MOCHI_POSTGAME = (
    "Business is finally picking up.",
    "Apparently reopening an arcade means more work for me.",
    "...Not that I'm complaining.",
    "Don't tell Miao I said that.",
    "Someone asked for a refund on a plushie. I said no. Politely.",
)
CORE_POSTGAME = (
    L(CORE, "Welcome back, Player."),
    L(CORE, "Would you like to play one more game?"),
    L(CORE, "Participation is, of course, entirely optional."),
)
CORE_POSTGAME_TEXT = ("WELCOME BACK, PLAYER.", "WOULD YOU LIKE TO PLAY ONE MORE GAME?", "PARTICIPATION IS, OF COURSE, ENTIRELY OPTIONAL.")
EXIT_PROMPT = "THE DOORS ARE OPEN"
EXIT_QUESTION = "LEAVE FOR NOW?"
EXIT_CHOICES = ("STAY", "RETURN TO TITLE")
EXIT_NOTE = "YOUR PROFILE AND THE OPEN ARCADE ARE SAVED. COME BACK ANY TIME."


# ------------------------------------------------------------------ the speakers
def _core_icon():
    s = pygame.Surface((16, 16), pygame.SRCALPHA)
    c = CORE_COLOR
    pygame.draw.circle(s, scale_color(c, 0.35), (8, 8), 7)
    pygame.draw.circle(s, c, (8, 8), 7, 1)
    pygame.draw.circle(s, scale_color(c, 0.7), (8, 8), 4, 1)
    s.fill((255, 255, 255), (7, 7, 2, 2))
    return s


_faces = {}


def core_portrait(mood, context=None):
    face = _faces.get("core")
    if face is None:
        face = _faces["core"] = framed_portrait(_core_icon(), 2, CORE_COLOR)
    return face


def kevin_portrait(mood, context=None):
    from finale_art import kevin_face_sprite
    key = ("kevin", mood)
    face = _faces.get(key)
    if face is None:
        face = _faces[key] = framed_portrait(kevin_face_sprite(mood), 2, KEVIN_COLOR)
    return face


def visitor_portrait(mood, context=None):
    from finale_art import visitor_face_sprite
    face = _faces.get("visitor")
    if face is None:
        face = _faces["visitor"] = framed_portrait(visitor_face_sprite(), 2, VISITOR_COLOR)
    return face


register_speaker(CORE, Speaker(CORE, CORE_COLOR, core_portrait, blip="vend_hum"))
register_speaker(KEVIN, Speaker(KEVIN, KEVIN_COLOR, kevin_portrait))
register_speaker(VISITOR, Speaker(VISITOR, VISITOR_COLOR, visitor_portrait))
_ = Col     # (colours are only used above; kept importable for the scenes)
