# song2notes

`song2notes` is a local Python CLI app that listens to music through your microphone and gives a best-guess estimate of the song’s chord progression and vocal key.

Example output:

```text
Chords: G C D Em
Key: G major
```

The app runs locally. It does not upload audio, does not require an account, and does not save recordings.

---

## What it does

`song2notes` records audio from your default microphone until you press Enter, up to a maximum of 60 seconds.

After recording, it analyzes the audio locally and estimates:

- the likely chord progression
- the likely vocal key
- confidence diagnostics in verbose mode

Under the hood, it uses audio signal processing techniques such as chroma features, pitch detection, chord template matching, and key-profile estimation.

---

## Requirements

- Python 3.11+
- Ubuntu/Linux recommended
- A working microphone
- Miniconda, virtualenv, or another Python environment manager

System dependency for microphone support:

```bash
sudo apt update
sudo apt install portaudio19-dev
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/sidify/song2notes.git
cd song2notes
```

Create and activate a Conda environment:

```bash
conda create -n song2notes python=3.11
conda activate song2notes
```

Install the package:

```bash
pip install -e .
```

If you are installing development dependencies:

```bash
pip install -e ".[dev]"
```

---

## Running the app

Run:

```bash
song2notes record
```

The app will start listening through your default microphone.

You will see a message similar to:

```text
Recording 08.5s / 60s | Press Enter to stop
```

Play or sing the music you want to analyze.

Press Enter when you want to stop recording.

The app will then analyze the recorded audio and print the result:

```text
Chords: G C D Em
Key: G major
```

Recording automatically stops after 60 seconds if you do not press Enter.

---

## Verbose mode

Verbose mode shows the same result lines, followed by extra diagnostic information:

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

Use verbose mode when you want to understand how reliable the prediction is.

Low confidence usually means the recording was noisy, too quiet, clipped, or musically ambiguous.

---

## Useful commands

Show help:

```bash
song2notes --help
```

Show record command help:

```bash
song2notes record --help
```

Show version:

```bash
song2notes --version
```

Run tests:

```bash
pytest
```

---

## How it works

The app follows this approximate pipeline:

```text
microphone audio
→ preprocessing
→ audio quality analysis
→ chroma feature extraction
→ chord template matching
→ vocal pitch tracking
→ key estimation
→ result formatting
```

For chord detection, the app converts audio into chroma features. Chroma features summarize musical pitch energy across 12 pitch classes:

```text
C C# D D# E F F# G G# A A# B
```

It then compares the detected pitch energy against major and minor chord templates.

For key detection, the app tracks vocal pitch frequencies, converts them into pitch classes, builds a pitch-class histogram, and compares that histogram against simple major/minor key profiles.

---

## Limitations

This is an early v1 project.

Accuracy is best with:

- clear audio
- simple pop/rock songs
- major and minor triads
- moderate volume
- low background noise

The app may be inaccurate with:

- jazz harmony
- dense mixes
- live recordings
- noisy rooms
- unclear vocals
- advanced chords
- non-standard tuning
- fast chord changes
- heavy reverb or effects

Microphone input is especially challenging because it captures vocals, instruments, drums, room noise, speaker coloration, and reverb all at once.

---

## Privacy

`song2notes` runs locally.

It does not:

- upload audio
- save recordings
- require an account
- use cloud APIs
- send telemetry

Audio is kept in memory during analysis.

---

## Project status

This project is currently a v1 learning and experimentation project focused on:

- Python CLI development
- local audio processing
- pitch detection
- chord estimation
- key estimation
- music information retrieval

Contributions, ideas, and feedback are welcome.
