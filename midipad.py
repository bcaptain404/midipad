#!/usr/bin/env python3

from midiutil import MIDIFile
import sys

# --- base guitar-friendly triads (root position) ---
BASE_CHORDS = {
    "C":  [60, 64, 67],
    "D":  [62, 66, 69],
    "E":  [64, 67, 71],
    "F":  [65, 69, 72],
    "G":  [67, 71, 74],
    "A":  [69, 73, 76],
    "B":  [71, 75, 79],

    "Cm": [60, 63, 67],
    "Dm": [62, 65, 69],
    "Em": [64, 67, 71],
    "Fm": [65, 68, 72],
    "Gm": [67, 70, 74],
    "Am": [69, 72, 76],
    "Bm": [71, 74, 78],
}


def shift_octave(notes, shift):
    return [n + (12 * shift) for n in notes]


def apply_tuning(notes, tuning):
    return [n + tuning for n in notes]


def parse(tokens):
    events = []

    octave_state = 0
    tuning_state = 0

    for raw in tokens:
        token = raw.strip()

        if not token:
            continue

        # HOLD
        if token == "~":
            events.append(("HOLD",))
            continue

        # structural separator
        if token == ";":
            continue

        # global tuning shift (^ / v)
        for c in token:
            if c == "^":
                tuning_state += 1
            elif c == "v":
                tuning_state -= 1

        token = token.replace("^", "").replace("v", "")

        # octave shift (> / <)
        for c in token:
            if c == ">":
                octave_state += 1
            elif c == "<":
                octave_state -= 1

        token = token.replace(">", "").replace("<", "")

        if not token:
            continue

        # staccato
        staccato = token.endswith(".")
        if staccato:
            token = token[:-1]

        # slide
        slide = None
        if "/" in token:
            base, slide = token.split("/")
            token = base

        events.append(("CHORD", token, staccato, slide, octave_state, tuning_state))

    return events

STRING_MIDI = [40, 45, 50, 55, 59, 64]  # E2 A2 D3 G3 B3 E4


def parse_fingering(token):
    """
    Converts guitar tab-style voicing like x30023 into MIDI notes.
    """
    notes = []

    # ensure 6 strings
    if len(token) != 6:
        return None

    for i, ch in enumerate(token):
        if ch.lower() == "x":
            continue
        if ch.isdigit():
            notes.append(STRING_MIDI[i] + int(ch))
        else:
            return None

    return notes


def main():
    if len(sys.argv) < 2:
        print('Usage: ./to_midi.py "vvv Em ~ C ~ ; G ~ Fm. Fm/A~"')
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

        notes = parse_fingering(chord)

        if notes is None:
            # fallback to chord dictionary (Em, G, etc.)
            if chord in BASE_CHORDS:
                notes = BASE_CHORDS[chord]
            else:
                continue  # unknown token

            notes = shift_octave(notes, oct_shift)
            notes = apply_tuning(notes, tuning)

            dur = step * (0.25 if staccato else 1.0)

            for n in notes:
                midi.addNote(track, channel, n, time, dur, 100)

            if slide and slide in BASE_CHORDS:
                slide_notes = BASE_CHORDS[slide]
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
