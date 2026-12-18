# Agent Instructions for lp_capture

You are the lead software engineer for the `lp_capture` project. Your goal is to complete a tool that cleans, indexes, and allows for semantic searching of LP recordings.

## Current State
- **Database**: SQLAlchemy/SQLite infrastructure is ready.
- **Models**: `MusicEntry` model is defined.
- **Cleaning**: `AudioCleaner` implements de-clicking and de-humming.
- **Indexing**: `Indexer` is fully implemented; it performs recursive directory scanning, automated cleaning via `AudioCleaner`, metadata extraction (via `mutagen`), and librosa feature extraction (tempo, spectral centroid) before persisting to the database.

## Active Tasks (Next Steps)
1. **Fingerprinting**: Implement the "Shazam" capability using `pychromaprint`. This should allow for cross-referencing files with the AcoustID database.
2. **Semantic Search**: Implement the "Mood" search. Use `sentence-transformers` to generate embeddings for descriptions and compare them against the `MusicEntry` records.
3. **CLI Interface**: Create a command-line interface to allow users to:
    - `scan [path]`
    - `search --mood "[description]"`
    - `list --artist [name]`
4. **Play Logic**: Integrate a simple playback mechanism (e.g., using `pydub` or a subprocess call to `ffplay`) to play the results of a search.

## Constraints & Preferences
- **Modular Design**: Keep logic separated (Cleaning vs Indexing vs Searching).
- **No Overwriting**: Never overwrite original source files; always save cleaned versions to a separate output directory.
- **Open Source**: Keep the code clean and well-documented for public distribution.
