# Public Web Version

This folder contains a browser-based version of the Voice Assistant project. It uses the browser microphone (Chrome/Edge Speech Recognition) and browser text-to-speech. Notes and reminders are stored in the visitor's browser using localStorage.

## Local run

```bash
pip install -r web_requirements.txt
python web_app.py
```

Open http://127.0.0.1:5000

## Deploy on Render

The repository root contains `render.yaml`. Create a new Web Service in Render and connect this GitHub repository. Render can detect the Blueprint file and create the service. The service runs `gunicorn web_app:app`.

The existing GitHub Pages website and the Python desktop files (`gui.py`, `main.py`) are not replaced. The browser app is a web port of the main study, jobs, timer, reminders, notes and aptitude features. Windows-only actions (opening Notepad/Calculator, reading the local PC system information, and local microphone access through PyAudio) are not available to a public web server.
