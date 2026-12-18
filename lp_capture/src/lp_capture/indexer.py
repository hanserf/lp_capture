import os
import numpy as np
import librosa
from typing import List, Optional
from pathlib import Path
from mutagen import File as MutagenFile
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import MusicEntry
from .cleaner import AudioCleaner

class Indexer:
    """
    Handles the discovery, cleaning, feature extraction, and persistence
    of LP recordings into the database.
    """
    def __init__(self, output_dir: str):
        """
        Initialize the Indexer with a directory for cleaned audio files.
        
        Args:
            output_dir (str): Path where cleaned files will be saved.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def scan_and_index(self, source_dir: str):
        """
        Scans a directory for audio files, cleans them, extracts features,
        and saves the records to the database.

        Args:
            source_dir (str): The directory containing raw LP recordings.
        """
        db = SessionLocal()
        source_path = Path(source_dir)
        
        if not source_path.exists():
            print(f"Error: Source directory {source_dir} does not exist.")
            return

        # Supported extensions
        extensions = ('.mp3', '.wav', '.flac', '.m4a', '.ogg')
        
        print(f"Starting scan of {source_path}...")
        files_indexed = 0
        
        for file_path in source_path.rglob('*'):
            if file_path.suffix.lower() in extensions:
                try:
                    self._process_file(file_path, db)
                    files_indexed += 1
                    print(f"Successfully indexed: {file_path.name}")
                except Exception as e:
                    print(f"Failed to index {file_path}: {e}")
        
        print(f"Scan complete. Total files indexed: {files_indexed}")
        db.close()

    def _process_file(self, input_path: Path, db: Session):
        """
        The internal pipeline for a single file: 
        Clean -> Extract Metadata -> Extract Audio Features -> Save.
        """
        # 1. Define output path 
        # To avoid collisions, we use the filename. If there are duplicates, 
        # we could append a counter, but for now, we assume unique names.
        output_path = self.output_dir / input_path.name
        
        # 2. Clean the audio
        # AudioCleaner.process handles Load -> De-click -> De-hum -> Save
        cleaned_path = AudioCleaner.process(str(input_path), str(output_path))
        
        # 3. Extract Metadata using Mutagen
        audio = MutagenFile(str(input_path))
        artist = "Unknown"
        album = "Unknown"
        genre = "Unknown"
        raw_metadata = ""

        if audio:
            # Mutagen returns lists for most keys
            if 'artist' in audio: artist = str(audio['artist'][0])
            if 'album' in audio: album = str(audio['album'][0])
            if 'genre' in audio: genre = str(audio['genre'][0])
            raw_metadata = str(audio.tags) if hasattr(audio, 'tags') else str(audio)

        # 4. Extract Audio Features using Librosa
        # We load the cleaned file to get the high-quality features
        y, sr = librosa.load(cleaned_path, sr=None)
        
        # Tempo extraction
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        # tempo is often a single float or a tiny array depending on version
        if isinstance(tempo, (np.ndarray, list)):
            tempo = float(tempo[0])
        else:
            tempo = float(tempo)

        # Spectral Centroid (mean over time)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        avg_spectral_centroid = float(np.mean(spectral_centroids))

        # 5. Save to Database
        entry = MusicEntry(
            file_path=str(cleaned_path),
            file_name=input_path.name,
            artist=artist,
            album=album,
            genre=genre,
            tempo=tempo,
            spectral_centroid=avg_spectral_centroid,
            raw_metadata=raw_metadata
        )
        
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry
