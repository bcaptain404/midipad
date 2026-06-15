# Text-to-MIDI Guitar Notation System

NOTE: this script was generated 100% with ChatGPT.

A lightweight text-based notation system for quickly sketching harmonic ideas and converting them into MIDI.

Designed for guitar-oriented writing: chords, register shifts, and global tuning offsets without traditional staff notation.

Example usage: ./midipad.py '^^ Em F G C. E' && { sleep 0.1 ; vlc out.mid ;  }

TODO: more notation for timing (half-notes, etc)

---

## Overview

Convert simple text into MIDI using stateful parsing.

Supports:
- chords (C, Em, F, etc.)
- timing (`~`)
- octave shifts (`>` `<`)
- tuning shifts (`^` `v`)
- staccato (`.`)
- slides (`/`)

---

## Core Concept

Each token = one time step unless modified.

Example:
Em ~ C ~ ; G ~ Fm. Fm/A~

---

## Chords

Major:
C D E F G A B

Minor:
Am Em Fm etc.

---

## Timing

~ = hold / rest

; = structural only

---

## Articulation

. = staccato

---

## Octave Control

> raise octave (persistent)
< lower octave (persistent)

Stackable:
> >> << etc.

---

## Tuning Control

^ = +1 semitone (persistent)
v = -1 semitone (persistent)

Example:
vvv Em ~ C ~

---

## Slash Chords

Chord/Bass form (approximate overlay):

Fm/A

---

## Default Behavior

Root-position triads in guitar-friendly register.

---

## Example

vvv Em > C ~ ; G ~ Fm. Fm/A~

---

## Notes

- Not rhythm-accurate
- Not fretboard-constrained
- MIDI is symbolic output

---

## Future Ideas

- real guitar voicing engine
- fretboard constraints
- tab export
