# Resrecon

Reads Mac trackpad multitouch data and pushes the detected face/module state to a Firebase Realtime Database.

## Setup

1. `pip install firebase-admin`
2. Download a service-account key from the Firebase console and keep it **outside** this folder (e.g. `~/.secrets/firebase-key.json`).
3. `export GOOGLE_APPLICATION_CREDENTIALS="$HOME/.secrets/firebase-key.json"`
4. `python send.py`

Never commit key files; `.gitignore` blocks the common names.
