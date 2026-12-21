#!/bin/bash

if [ -f /home/user/.venv/bin/activate ]; then
    . /home/user/.venv/bin/activate
fi

# Execute command if given or drop into shell
if [ "$#" -eq 0 ]; then
    exec bash
else
    exec "$@"
fi
