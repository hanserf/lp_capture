import re

file_path = 'src/lp_capture/indexer.py'

with open(file_path, 'r') as f:
    content = f.read()

# Remove double backslashes before quotes
# and handle the escaped docstrings
content = content.replace('\\"', '"').replace('\\\\', '\\')

with open(file_path, 'w') as f:
    f.write(content)
