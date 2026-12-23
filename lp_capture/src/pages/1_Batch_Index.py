import streamlit as st
import os
import sys

# Add the project root to the python path
# Since this file is in src/pages/, we go up two levels to reach the root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from src.indexer import Indexer

st.header("📂 Scan & Index New Files")
st.write("Provide a directory path containing raw LP recordings. The tool will clean them, extract features, and add them to the database.")

source_dir = st.text_input("Source Directory Path", placeholder="/path/to/your/lps")
dry_run = st.checkbox("Dry Run (No Database Writes)", value=False)

if st.button("Start Indexing"):
    if source_dir:
        if os.path.exists(source_dir):
            with st.spinner(f"Scanning {source_dir}..."):
                output_dir = os.path.abspath("./cleaned_lps")
                indexer = Indexer(output_dir=output_dir, dry_run=dry_run)
                indexer.scan_and_index(source_dir, dry_run=dry_run)
                st.success("Indexing complete!")
        else:
            st.error("Directory path does not exist.")
    else:
        st.warning("Please enter a valid path.")
else:
    st.warning("Please enter a source directory.")
