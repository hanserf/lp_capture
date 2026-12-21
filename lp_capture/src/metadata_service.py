import requests
import os
from typing import Optional, Dict, Any
from .fingerprinter import Fingerprinter

class MetadataService:
    """
    Handles fetching metadata from external services like AcoustID.
    """
    
    # AcoustID API details
    # Base URL: https://api.acoustid.com/v2
    
    def __init__(self):
        # The API key should be provided via an environment variable
        self.api_key = os.getenv("ACOUSTID_API_KEY")

    def fetch_metadata(self, fingerprint: str, file_path: str) -> Dict[str, Any]:
        """
        Queries AcoustID to get metadata based on a Chromaprint.
        
        Args:
            fingerprint (str): The Chromaprint string.
            file_path (str): Path to the file (required by AcoustID for identification).
            
        Returns:
            Dict: The metadata returned by AcoustID, or an empty dict if failed.
        """
        if not self.api_key:
            print("[Warning] ACOUSTID_API_KEY is not set. Skipping metadata fetch.")
            return {}

        url = "https://api.acoustid.com/v2"
        params = {
            "client_id": "lp_capture_app", # Identifier for the app
            "token": self.api_key,
            "recording_paths": file_path,
            "received_fields": "title,artist,album,genre",
        }
        
        # AcoustID expects the Chromaprint in the 'fingerprint' field
        data = {
            "fingerprint": fingerprint
        }

        try:
            response = requests.post(url, params=params, json=data)
            response.raise_for_status()
            result = response.json()
            
            # AcoustID returns a list of matches; we take the first one
            if result.get("error") == 0 and result.get("results"):
                return result["results"][0]
            else:
                print(f"[AcoustID] No results found or error: {result.get('error')}")
                return {}
        except Exception as e:
            print(f"[AcoustID] Request failed: {e}")
            return {}
