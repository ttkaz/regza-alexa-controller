"""REGZA remote control key codes.

Confirmed on REGZA 55Z700X via:
    GET http://<REGZA_IP>/remote/remote.htm?key=<KEY_CODE>

A successful command returns the text "0".

The codes in REMOTE_KEYS_CONFIRMED were verified on an actual 55Z700X.
REMOTE_KEYS_CANDIDATE contains known REGZA-compatible codes that have not
yet been verified on this unit.
"""

REMOTE_KEYS_CONFIRMED = {
    # Power
    "power": "40BF12",
    "power_on": "40BF7E",
    "power_off": "40BF7F",

    # Volume
    "volume_up": "40BF1A",
    "volume_down": "40BF1E",
    "mute": "40BF10",

    # Channel
    "channel_up": "40BF1B",
    "channel_down": "40BF1F",

    # Numeric keys
    "1": "40BF01",
    "2": "40BF02",
    "3": "40BF03",
    "4": "40BF04",
    "5": "40BF05",
    "6": "40BF06",
    "7": "40BF07",
    "8": "40BF08",
    "9": "40BF09",
    "10": "40BF0A",
    "11": "40BF0B",
    "12": "40BF0C",

    # Broadcast selection (CS: contract confirmation screen observed)
    "terrestrial": "40BF7A",
    "bs": "40BF7C",
    "cs": "40BF7D",

    # Color buttons
    "blue": "40BF73",
    "red": "40BF74",
    "green": "40BF75",
    "yellow": "40BF76",

    # Broadcast features
    "data": "43BC14",
    "subtitle": "43BC52",
}

REMOTE_KEYS_CANDIDATE = {
    # Navigation
    "up": "40BF3E",
    "down": "40BF3F",
    "left": "40BF5F",
    "right": "40BF5B",
    "enter": "40BF3D",
    "back": "40BF3B",

    # Broadcast / input
    "input": "40BF0F",
    "epg": "40BF6E",

    # Playback / recording
    "recordings": "40BE28",
    "play": "40BE2D",
    "stop": "40BE2B",
    "pause": "40BF50",
    "skip_30": "40BE22",
    "back_10": "40BE23",
    "record": "40BF86",

    # Other
    "display": "40BF1C",
    "audio": "40BF13",
    "off_timer": "40BF17",
    "quick": "40BF27",
    "screen_size": "40BF2B",
    "exit": "40BF3C",
    "program_info": "40BF71",
    "settings": "40BFD0",

    # HDMI direct selection
    "hdmi1": "40BE37",
    "hdmi2": "40BE38",
    "hdmi3": "40BE39",
    "hdmi4": "40BE3A",
}

REMOTE_KEYS = {
    **REMOTE_KEYS_CANDIDATE,
    **REMOTE_KEYS_CONFIRMED,
}

__all__ = [
    "REMOTE_KEYS",
    "REMOTE_KEYS_CONFIRMED",
    "REMOTE_KEYS_CANDIDATE",
]
