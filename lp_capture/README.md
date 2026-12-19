# lp_capture

`lp_capture` is a specialized Python tool designed for the preservation and analysis of LP records. It provides a complete pipeline for cleaning audio (removing clicks and hum), indexing records with both metadata and acoustic features, and providing a multi-interface search experience for discovery.

## Project Overview

This project serves as an end-to-end solution for managing a collection of LP recordings. It handles the transformation of raw audio into "cleaned" assets, maintains a searchable database of these records, and offers two primary access points:
- **Streamlit Dashboard**: For high-level management, visualization, and record interaction.
- **FastAPI Backend**: To provide programmatic access to record data and metadata.

## Architecture & Tech Stack

- **Source Code**: Located in `src/lp_capture/`.
- **Database**: SQLite with SQLAlchemy ORM (`lp_record.db`).
- **Audio Processing**: 
    - `librosa` for feature extraction.
    - `scipy` for Digital Signal Processing (DSP) filters.
    - `soundfile` for robust audio I/O.
- **Metadata Management**: `mutagen` for reading and parsing file tags.
- **Acoustic Analysis**: `pychromaprint` for AcoustID cross-referencing.

## Core Capabilities

### Audio Cleaning
- **De-Humming**: Applies a high-pass filter at 60Hz (US standard) to remove electrical hum.
- **De-Clicking**: Uses spike detection with a threshold of 0.1 to remove surface noise.

### Acoustic Fingerprinting & Analysis
- **AcoustID Integration**: Uses `pychromaprint` for consistent identification.
- **Mood Mapping**: Automated classification of records based on acoustic features:
    - **Melancholic**: Low Tempo (< 90 BPM) & Low Brightness.
    - **Uplifting**: High Tempo (> 110 BPM) & High Brightness.
    - **Bright**: High Spectral Centroid (> 60,000).

## Engineering Rules

1. **Immutability**: Original source files must never be overwritten. All processing outputs are saved to a dedicated `cleaned` directory.
2. **Pipeline Order**: Cleaning logic (`cleaner.py`) must always precede indexing logic (`indexer.py`). The database only references "cleaned" files.
3. **Logging**: Every major operation (cleaning, indexing success, or failure) must be logged with the associated filename.
4. **Database Integrity**: Use `session.merge()` to prevent duplicate entries when re-indexing existing folders.

## Installation & Build

To build the distribution wheel for `lp_capture`, follow the standardized build workflow:

### Prerequisites
Ensure the following dependencies are installed:
```bash
pip install setuptools wheel build
```

### Build Process
The project supports both modern and legacy configuration files:
- **Modern (pyproject.toml)**:
  ```bash
  python3 -m build --wheel
  ```
- **Legacy (setup.py)**:
  ```bash
  python3 -m build --wheel
  # OR
  python3 setup.py bdist_wheel
  ```

### Verification
After building, verify the generated wheels in the `dist/` directory:
```bash
ls -lh dist/
```

## Future Roadmap
- **Semantic Search**: Implementation of `sentence-transformers` to allow natural language "mood" queries.
- **Advanced Signal Processing**: Integration of sophisticated noise reduction algorithms beyond standard high-pass filtering.
