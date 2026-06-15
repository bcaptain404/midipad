#!/usr/bin/env python3

from midiutil import MIDIFile
import sys

# --- base guitar-friendly voicings (root position triads) ---
BASE_CHORDS = {
    "Em": [52, 55, 59],  # E3 G3 B3
    "C":  [48, 52, 55],  # C3 E3 G3
    "G":  [55, 59, 62],  # G3 B3 D4
    "Fm": [53, 56, 60],  # F3 Ab3 C4
    "A":  [57, 61, 64],  # A3 C#4 E4
}

def shift_octave(notes, shift):
    return [n + (12 * shift) for n in notes]


def parse(tokens):
    events = []
    octave_state = 0

    for raw in tokens:
        token = raw.strip()

        # structural
        if token == "~":
            events.append(("HOLD", None))
            continue
        if token == ";":
            continue

        # octave state changes (persistent)
        if ">" in token or "<" in token:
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

        events.append(("CHORD", token, staccato, slide, octave_state))

    return events


def main():
    if len(sys.argv) < 2:
        print('Usage: ./to_midi.py "Em ~ C ~ ; G ~ Fm. Fm/A~"')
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
        kind = ev[0]

        if kind == "HOLD":
            time += step
            continue

        _, chord, staccato, slide, shift = ev

        if chord in BASE_CHORDS:
            notes = shift_octave(BASE_CHORDS[chord], shift)

            dur = step * (0.25 if staccato else 1.0)

            for n in notes:
                midi.addNote(track, channel, n, time, dur, 100)

            # crude slide approximation
            if slide and slide in BASE_CHORDS:
                slide_notes = shift_octave(BASE_CHORDS[slide], shift)
                overlap = time + dur * 0.5
                for n in slide_notes:
                    midi.addNote(track, channel, n, overlap, step, 100)

        time += step

    with open("out.mid", "wb") as f:
        midi.writeFile(f)

    print("Wrote out.mid")


if __name__ == "__main__":
    main()
