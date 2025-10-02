@echo off
REM Kích hoạt venv rồi chạy ingest
call .venv\Scripts\activate
python ingest_pipeline.py --input ".\dataset"
pause
