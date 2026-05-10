SHARP_TO_FLAT = {
    "C#": "Db",
    "D#": "Eb",
    "F#": "Gb",
    "G#": "Ab",
    "A#": "Bb",
}

FLAT_KEYS = {
    "F major",
    "Bb major",
    "Eb major",
    "Ab major",
    "Db major",
    "Gb major",
    "D minor",
    "G minor",
    "C minor",
    "F minor",
    "Bb minor",
    "Eb minor",
}


def _base_key(key_name: str) -> str:
    return key_name.split("/")[0].strip()


def spell_chord_for_key(chord_name: str, key_name: str) -> str:
    key_context = _base_key(key_name)

    is_minor = chord_name.endswith("m")
    root = chord_name[:-1] if is_minor else chord_name

    if key_context in FLAT_KEYS:
        root = SHARP_TO_FLAT.get(root, root)

    if is_minor:
        return f"{root}m"

    return root


def spell_chords_for_key(chords: list[str], key_name: str) -> list[str]:
    return [spell_chord_for_key(chord, key_name) for chord in chords]