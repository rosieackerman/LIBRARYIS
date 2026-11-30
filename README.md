# Library Concept A+ Prototype

Standalone Python/Flask prototype for the Capstone Design project. It demonstrates book search, availability and location information, borrowing/returning guidance, mismatch reporting, case tracking, staff verification, correction recording, and case monitoring.

## Requirements

- Python 3.10 or newer
- Flask

## Run on Windows

Open Command Prompt inside this folder and run:

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

Open `http://127.0.0.1:5000` in a browser.

Staff demo password: `staff123`

## Prototype boundary

This prototype uses sample data in a local SQLite database. It is not connected to the live President University Library system and must not be used to claim live status accuracy, real-time integration, or production uptime.

## Reset sample data

Stop the application, delete `library_prototype.db`, then run `py app.py` again.
