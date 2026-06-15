# Text-to-MIDI Guitar Notation System

NOTE: this script was generated 100% with ChatGPT.

A lightweight text-based notation system for sketching guitar-based harmonic ideas and converting them into MIDI.

Designed for guitar-oriented writing: chords, fingerings, register shifts, and tuning offsets without staff notation.

---

## Example usage

```bash
./midipad.py '^^ Em F G C. E' && { sleep 0.1 ; vlc out.mid ; }
```

---

## Overview

Convert simple text into MIDI using stateful parsing.

Supports:
- chord names (Em, Eb, F#, etc)
- guitar fingerings (x30023)
- octave shifts (`>` `<`)
- tuning shifts (`^` `v`)
- staccato (`.`)
- slides (`/`)
- rests (`~`)

---

## Core Concept

Each token represents one time step unless modified.

Example:

Em ~ C ~ ; G ~ Fm. Fm/A~

---

## Input Modes

### 1. Chord names

C D E F G A B
Am Em Fm Eb D# F# etc (enharmonic-safe)

Enharmonics:
- Eb = D#
- Db = C#
- E# = F
- Fb = E

---

### 2. Guitar fingerings

x30023
x32010

E A D G B E mapping

- x = mute
- digits = fret numbers

Overrides chord names.

---

## Timing

~ = rest / hold

---

## Articulation

. = staccato (shorter note)

---

## Octave Control

> raise octave
< lower octave

---

## Tuning Control

^ +1 semitone
v -1 semitone

---

## Slides

Em/Am or x30023/x32010

Creates overlap transition.

---

## Slash Chords

Approximate symbolic overlay.

Fm/A

---

## Enharmonic System

Eb ↔ D# unified internally

Db ↔ C#

E# → F

Fb → E

---

## Priority Order

1. Guitar fingering
2. Chord name
3. Skip unknown

---

## Notes

- Not rhythm accurate
- MIDI is symbolic, not performance-realistic

---

## Future Ideas

- strumming engine
- fretboard constraint solver
- key-aware spelling (Eb vs D# context)
- tab export
