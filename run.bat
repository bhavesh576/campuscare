@echo off
start cmd /k "cd backend && py -m venv .venv && call .venv\Scripts\activate && pip install -r requirements.txt && uvicorn main:app --reload"
start cmd /k "cd frontend && py -m http.server 5500"
