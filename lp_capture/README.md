# lp_capture

A professional-grade Python tool for managing, cleaning, and indexing home-recorded LP collections.

## Overview
`lp_capture` is designed to automate the tedious parts of maintaining a vinyl collection. It takes raw recordings of LPs and:
1. **Restores** the audio by removing common storage artifacts like clicks and low-frequency hum.
2. **Identifies** metadata (Artist, Album, Genre) from both file tags and directory structure.
3. **Indexes** acoustic features (Tempo, Brightness) into a SQLite database.
4. **Searches** the library using "Mood" descriptions (e.g., "dark and atmospheric" or "uplifting jazz").

## Technologies
- **Audio Processing**: Librosa, Scipy, Soundfile
- **Database**: SQLAlchemy, SQLite
- **Metadata**: Mutagen
- **Machine Learning**: Scikit-learn, Sentence-Transformers (for semantic search)

## Project Structure
- `src/lp_capture/database.py`: Handles SQLite connections and session management.
- `src/lp_capture/models.py`: Defines the database schema (MusicEntry).
- `src/lp_capture/cleaner.py`: Contains DSP logic for de-clicking and de-humming.
- `src/lp_capture/indexer.py`: The main engine that scans folders, cleans files, and populates the DB.
- `requirements.txt`: List of necessary dependencies.
- `setup.py`: Package installation configuration.
