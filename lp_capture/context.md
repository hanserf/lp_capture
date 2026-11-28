# Project Context: lp_capture

## Purpose
A Python-based tool to process, clean, and semantically index a library of LP recordings.

## Architecture Summary
- **Storage**: SQLite database storing metadata, acoustic features (tempo, spectral centroid), and file paths.
- **Source Handling**: The tool reads raw audio files and saves a "cleaned" version to a dedicated library folder.
- **Cleaning Pipeline**:
    - De-clicking (Amplitude spike detection and interpolation).
    - De-humming (High-pass Butterworth filter at 60Hz).
- **Indexing Pipeline**:
    - Scans a directory recursively.
    - Extracts tags via Mutagen.
    - Extracts features via Librosa.
    - Saves to database via SQLAlchemy.

## File Mapping
- `database.py`: SQLite/SQLAlchemy boilerplate.
- `models.py`: Database schema (MusicEntry).
- `cleaner.py`: DSP logic (Butterworth filters, peak detection).
- `indexer.py`: The bridge between file system and database.

## Key Variables/Paths
- `DATABASE_URL`: Points to `lp_record.db` in the project root.
- `MusicEntry`: The primary data object.
- `Spectral Centroid`: Used as a proxy for "brightness" in mood searches.
- `Tempo`: Used to differentiate between fast/slow tracks.
