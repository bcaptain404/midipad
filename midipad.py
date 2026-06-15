#!/usr/bin/env python3

from midiutil import MIDIFile
import sys

# ----------------------------
# GUITAR FINGERING MAP
# ----------------------------
STRING_MIDI = [40, 45, 50, 55, 59, 64]  # E A D G B E


def parse_fingering(token):
    if len(token) != 6:
        return None

    notes = []
    for i, ch in enumerate(token):
        if ch.lower() == "x":
            continue
        if ch.isdigit():
            notes.append(STRING_MIDI[i] + int(ch))
        else:
            return None
    return notes


# ----------------------------
# NORMALIZATION (FIXED + RELIABLE)
# ----------------------------
def normalize(token):
    token = token.strip()

    # remove articulation noise
    token = token.replace(".", "")
    token = token.replace(",", "")

    # unify casing
    token = token.upper()

    # enharmonic mapping (FULLY CONSISTENT)
    enharmonics = {
        "DB": "C#",
        "C#": "C#",

        "EB": "D#",
        "D#": "D#",

        "E#": "F",
        "FB": "E",

        "GB": "F#",
        "F#": "F#",

        "AB": "G#",
        "G#": "G#",

        "BB": "A#",
        "A#": "A#",
    }

    return enharmonics.get(token, token)


# ----------------------------
# TOKEN PARSER
# ----------------------------
def parse(tokens):
    events = []

    octave_state = 0
    tuning_state = 0

    for raw in tokens:
        token = raw.strip()
        if not token:
            continue

        if token == "~":
            events.append(("HOLD",))
            continue

        if token == ";":
            continue

        for c in token:
            if c == "^":
                tuning_state += 1
            elif c == "v":
                tuning_state -= 1

        token = token.replace("^", "").replace("v", "")

        for c in token:
            if c == ">":
                octave_state += 1
            elif c == "<":
                octave_state -= 1

        token = token.replace(">", "").replace("<", "")

        staccato = token.endswith(".")
        if staccato:
            token = token[:-1]

        slide = None
        if "/" in token:
            base, slide = token.split("/")
            token = base

        events.append(("CHORD", token, staccato, slide, octave_state, tuning_state))

    return events


# ----------------------------
# BASE CHORDS (ALL KEYS CONSISTENT)
# ----------------------------
BASE_CHORDS = {
    "C":  [60, 64, 67],
    "C#": [61, 65, 68],
    "D":  [62, 66, 69],
    "D#": [63, 67, 70],
    "E":  [64, 67, 71],
    "F":  [65, 69, 72],
    "F#": [66, 70, 73],
    "G":  [67, 71, 74],
    "G#": [68, 72, 75],
    "A":  [69, 73, 76],
    "A#": [70, 74, 77],
    "B":  [71, 75, 79],

    "CM": [60, 63, 67],
    "C#M": [61, 64, 68],
    "DM": [62, 65, 69],
    "D#M": [63, 66, 70],
    "EM": [64, 67, 71],
    "FM": [65, 68, 72],
    "F#M": [66, 69, 73],
    "GM": [67, 70, 74],
    "G#M": [68, 71, 75],
    "AM": [69, 72, 76],
    "A#M": [70, 73, 77],
    "BM": [71, 74, 78],
}


# ----------------------------
# TRANSFORMS
# ----------------------------
def shift_octave(notes, shift):
    return [n + (12 * shift) for n in notes]


def apply_tuning(notes, tuning):
    return [n + tuning for n in notes]


# ----------------------------
# MAIN
# ----------------------------
def main():
    if len(sys.argv) < 2:
        print('Usage: ./to_midi.py "Em x30023 ~ Eb ~ F#m."')
        sys.exit(1)

    tokens = sys.argv[1].split()
    events = parse(tokens)

    midi = MIDIFile(1)
    track = 0
    channel = 0
    midi.addTempo(track, 0, 120)

    time = 0
    step = 1

    for ev in events:
        if ev[0] == "HOLD":
            time += step
            continue

        _, chord, staccato, slide, oct_shift, tuning = ev

        # ----------------------------
        # NORMALIZE (THIS FIXES EB)
        # ----------------------------
        chord = normalize(chord)
        if slide:
            slide = normalize(slide)

        # ----------------------------
        # PRIORITY 1: fingering
        # ----------------------------
        notes = parse_fingering(chord)

        # ----------------------------
        # PRIORITY 2: chord fallback
        # ----------------------------
        if notes is None:
            if chord in BASE_CHORDS:
                notes = BASE_CHORDS[chord]
            else:
                time += step
                continue

        notes = shift_octave(notes, oct_shift)
        notes = apply_tuning(notes, tuning)

        dur = step * (0.25 if staccato else 1.0)

        for n in notes:
            midi.addNote(track, channel, n, time, dur, 100)

        # ----------------------------
        # slide support
        # ----------------------------
        if slide:
            slide_notes = parse_fingering(slide)

            if slide_notes is None and slide in BASE_CHORDS:
                slide_notes = BASE_CHORDS[slide]

            if slide_notes:
                slide_notes = shift_octave(slide_notes, oct_shift)
                slide_notes = apply_tuning(slide_notes, tuning)

                overlap = time + dur * 0.5
                for n in slide_notes:
                    midi.addNote(track, channel, n, overlap, step, 100)

        time += step

    with open("out.mid", "wb") as f:
        midi.writeFile(f)

    print("Wrote out.mid")


if __name__ == "__main__":
    main()
