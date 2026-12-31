"""Editorial corrections for the frozen pre-cutover portrait briefs.

Match the original wording, never generic words such as left, right or angle.
Those words also describe scars, facial structure, clothing and lighting.
"""

_THREE_QUARTER = {
    "vertical three-quarter head-and-shoulders": "vertical head-and-shoulders",
    "vertical, three-quarter head-and-shoulders": "vertical head-and-shoulders",
    "head-and-shoulders three-quarter view, both eyes visible": "head-and-shoulders view",
    "Turn the head three quarters with both eyes visible; keep his expression attentive and composed, with a quiet upward gaze.": "Keep his expression quiet, attentive and composed.",
    ", turn his head three quarters and keep both eyes visible.": ".",
    ", visible in three-quarter view.": ".",
    "the gently arched nose seen in three-quarter view": "the gently arched nose clearly defined",
    "Turn him three-quarters right so": "Make sure",
    "in quiet three-quarter profile facing right": "with a quiet expression",
    "Use a slight three-quarter turn.": "",
    "an older man turned three-quarters left, with": "an older man with",
    "Pose three quarters left in": "Dress her in",
    "Turn three quarters right in": "Dress him in",
    "A three-quarter view, with": "Use",
    "An older face seen three-quarters toward the light.": "An older face in soft light.",
    "Turn him in three-quarter view to show": "Show",
    "Three-quarter turn to the right.": "",
    "Turn three-quarters left in": "Dress him in",
    "Three-quarter right, quiet and thoughtful.": "Quiet and thoughtful.",
    "Face three quarters right in": "Dress him in",
    "Three-quarter view in": "Use",
    "Left-facing three-quarter pose, indigo wool.": "Indigo wool.",
    "Three-quarter view right, dark teal mantle.": "Dark teal mantle.",
    "Three-quarter view left, blue wool.": "Blue wool.",
}

_PROFILE = {
    "Show his face in gentle profile.": "",
    "Show him in near profile with his eyes toward the light, in": "Show him in",
}

_TURNED = {
    "Turn toward the light in terracotta wool.": "Light his terracotta wool softly.",
    "Angle toward the right in": "Dress him in",
    "Hold his head upright, angled slightly left.": "Hold his head upright.",
    "Turn right in ": "Dress him in ",
    "Turn him slightly left.": "",
    "an older face turned to the left with": "an older face with",
    "His head tilts slightly above the loose neck of a dust-coloured tunic.": "Give him a loose-necked dust-coloured tunic.",
    "He turns to his left in": "Dress him in",
    "Turn his face toward the light on his right; a pale ochre mantle folds over the far shoulder.": "Light his face from his right. A pale ochre mantle folds over one shoulder.",
    "Turn his face to the right.": "",
    " and a slight leftward turn.": ".",
    "; turn gently to the left.": ".",
    "He turns slightly to his left; a clay-red woven mantle crosses the near shoulder.": "A clay-red woven mantle crosses one shoulder.",
    "Show him in a quiet left-facing pose with": "Give him a quiet expression and",
    "He turns a narrow sun-lined face to the right, one shoulder lifted slightly": "He has a narrow sun-lined face, one shoulder lifted slightly",
    "Show a slight left turn, light stubble": "Show light stubble",
    ", face turned left.": ".",
    " and a slight turn to the right.": ".",
    "Turn his head slightly toward the viewer's left, with": "Give him",
    "Gentle half smile facing right.": "Gentle half smile.",
    "Turn right into the light.": "Let light fall across his face.",
    "Slightly bowed head, lifted gaze to the left.": "",
    "Turn slightly right, the curls drawn back": "Draw the curls back",
    "Gather curls at the nape, turn to the left and": "Gather curls at the nape and",
    "Slight rightward turn in": "Dress him in",
    "Face turned left in": "Dress him in",
    "Face turned left, in": "Dress him in",
    "Turn left in": "Dress him in",
    "Face left in": "Dress him in",
}

_NEAR_FRONTAL = {
    "Place him nearly front-facing, with": "Give him",
    "Almost frontal and level-eyed, in": "Level-eyed, in",
    "Near frontal in": "Dress him in",
    "Nearly frontal, copper-red mantle.": "Copper-red mantle.",
}

# Gaze and shoulder orientation alone do not establish the head angle.
_OTHER = {
    "alert three-quarter gaze": "alert expression",
    "Adult with a slender profile.": "Adult with a slender build.",
    "Neutral living portrait before looking back": "Neutral living portrait before the incident",
    "Look slightly left in": "Dress him in",
    "His left shoulder faces the viewer; he wears": "He wears",
    "His right shoulder faces the viewer.": "",
    "His left shoulder is forward; muted brick-red fabric.": "Muted brick-red fabric.",
    "He looks slightly past the viewer, a light tawny shoulder wrap catching the daylight.": "A light tawny shoulder wrap catches the daylight.",
    "his near shoulder": "one shoulder",
    "Keep the long arched nose clear against the far cheek.": "Keep the long arched nose clearly defined.",
    "Look right, sunlight along": "Show sunlight along",
    ", glance a little to the right.": ".",
    "Turn his shoulders away slightly as his gaze meets the viewer.": "His gaze meets the viewer.",
    ", gazing to the right.": ".",
    ", near-frontal gaze.": ".",
    "Look slightly left with a questioning expression.": "Give him a questioning expression.",
    "Look left, amused.": "Amused expression.",
    "Look to the right in": "Dress her in",
    "Look gently left in": "Give her a gentle expression and dress her in",
    "Gaze left in": "Dress him in",
    "Looking left in": "Dress him in",
    "Looking to the right in": "Dress him in",
}

_REPLACEMENTS = _THREE_QUARTER | _PROFILE | _TURNED | _NEAR_FRONTAL | _OTHER


def classify_pose(prompt: str) -> str:
    """Identify the requested head position, never the pose in the actual image."""
    for label, phrases in (
        ("three-quarter", _THREE_QUARTER),
        ("profile", _PROFILE),
        ("turned", _TURNED),
        ("near-frontal", _NEAR_FRONTAL),
        ("frontal", ("frontal pose", "Face him forward", "He faces forward")),
    ):
        if any(phrase in prompt for phrase in phrases):
            return label
    return "unspecified"


def frontal_text(prompt: str) -> str:
    """Clean a copy for a new draft. The caller supplies the current frontal direction."""
    for old, new in _REPLACEMENTS.items():
        prompt = prompt.replace(old, new)
    return " ".join(prompt.split())
