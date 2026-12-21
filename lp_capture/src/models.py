from sqlalchemy import Column, Integer, String, Float, Text
from .database import Base

class MusicEntry(Base):
    __tablename__ = 'music_entries'

    id = Column(Integer, primary_key=True)
    file_path = Column(String, unique=True)
    file_name = Column(String)
    artist = Column(String)
    album = Column(String)
    genre = Column(String)
    # Features for "Mood" searching
    tempo = Column(Float)
    spectral_centroid = Column(Float)
    # Acoustic fingerprint for identification
    fingerprint = Column(String)
    # Raw data for similarity matching
    raw_metadata = Column(Text)
