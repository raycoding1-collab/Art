#!/bin/sh
# builds the film from the original sources
set -e
cd "$(dirname "$0")"
mkdir -p out qc
python3 src/fetch.py
python3 src/render.py
python3 src/mix.py
python3 src/check.py
python3 src/finish.py full small
