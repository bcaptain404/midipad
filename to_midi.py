#!/usr/bin/env python3

from midiutil import MIDIFile
import sys

# --- chord map (simple triads) ---
CHORDS = {
    "Em": [64, 67, 71],
    "C":  [60, 64, 67],
    "G":  [67, 71, 74],
    "Fm": [65, 68, 72],   # F minor (F Ab C)
    "A":  [69, 73, 76],   # A major
}

def parse(token):
    token = token.strip()

    if token == "~":
        return ("HOLD", None)
    if token == ";":
        return ("BAR", None)

    staccato = token.endswith(".")
    if staccato:
        token = token[:-1]

    slide = None
    if "/" in token:
        base, target = token.split("/")
        slide = target
        token = base

    return ("CHORD", token, staccato, slide)


def main():
    if len(sys.argv) < 2:
        print("Usage: to_midi.py \"Em ~ C ~ ; G ~ Fm. Fm/A~\"")
        sys.exit(1)

    data = sys.argv[1].split()

    midi = MIDIFile(1)
    track = 0
    channel = 0

    step = 1  # fixed time unit (timing-agnostic)
    time = 0

    midi.addTempo(track, 0, 120)  # irrelevant, just required

    pending_slide = None

    for token in data:
        kind, *rest = parse(token)

        if kind == "BAR":
            continue

        if kind == "HOLD":
            time += step
            continue

        chord, staccato, slide = rest

        # play chord
        if chord in CHORDS:
            duration = step * (0.25 if staccato else 1.0)

            for n in CHORDS[chord]:
                midi.addNote(track, channel, n, time, duration, 100)

            # slide handling (very rough: overlap next chord slightly)
            if slide and slide in CHORDS:
                overlap_time = time + duration * 0.5
                for n in CHORDS[slide]:
                    midi.addNote(track, channel, n, overlap_time, step, 100)

        time += step

    with open("out.mid", "wb") as f:
        midi.writeFile(f)

    print("Wrote out.mid")


if __name__ == "__main__":
    main()

