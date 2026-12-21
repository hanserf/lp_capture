# Agent Instructions for lp_capture
## project
This is the output of the linux `tree`command: 
```sh
user@container:/tmp/develop/$ tree
.
├── Agent.md
├── README.md
├── requirements.txt
├── setup.py
├── src
    ├── __init__.py
    ├── api.py
    ├── cleaner.py
    ├── cli.py
    ├── database.py
    ├── fingerprinter.py
    ├── indexer.py
    ├── metadata_service.py
    ├── models.py
    ├── spectrogram_utils.py
    └── ui_app.py
 
2 directories, 15 files

```
Always keep the above file tree up to date.
Whenever you create, move, or delete files, update the file tree

## App
lp_capture is a program for batch audio processing.

lp_capture provides a mean to analyze and remaster musical recordings. 
It is a test-bed for digital signal processing using python and librosa.
It provides a user interface in using streamlit.

The program also provides means of identifying music.
Song identification returns, song, artist and album.
Song identifaction uses music fingerprinting services available over apis.

The project contains a database. 
Processed songs can be stored in the database.

All tests
All processing output should be stored in `/tmp/proc` 
All outputs should be stored in `/tmp/output`

the database `lp_record.db` is found in `/tmp/db` and should keep track of changes to a file

It should be possible to create a profile to be applied to all files in a batch operation.


