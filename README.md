# song2notes

`song2notes` is a local Python CLI app that listens to music through your microphone and estimates the song’s chords and vocal key.

Example output:

```text
Chords: G C D Em
Key: G major
```

---

## Requirements

- Python 3.11+
- Linux/Ubuntu recommended
- Working microphone

For microphone support on Ubuntu:

```bash
sudo apt update
sudo apt install portaudio19-dev
```

---

## Installation

```bash
git clone https://github.com/sidify/song2notes.git
cd song2notes
conda create -n song2notes python=3.11
conda activate song2notes
pip install -e .
```

---

## Usage

Run:

```bash
song2notes record
```

The app starts listening from your default microphone.

Press Enter to stop recording and start analysis.

Maximum recording time is 60 seconds.

Example:

```text
Recording 08.5s / 60s | Press Enter to stop

Chords: G C D Em
Key: G major
```

---

## Verbose mode

```bash
song2notes record --verbose
```

Example:

```text
Chords: G C D Em
Key: G major
Chord confidence: 72%
Key confidence: 64%
Input level: Normal
Noise level: Moderate
Reliable vocal pitch frames: 183
```

---

## Useful commands

```bash
song2notes --help
song2notes record --help
song2notes --version
pytest
```

---

## How it works

`song2notes` records audio locally, extracts pitch/chroma features, compares them with major/minor chord templates, tracks vocal pitch, and estimates the likely key.

---

## Limitations

This is an early v1 project. Accuracy may vary with noisy rooms, unclear vocals, dense mixes, advanced chords, or non-standard tuning.

---

## Privacy

`song2notes` runs locally. It does not upload audio, save recordings, require accounts, or use cloud APIs.
