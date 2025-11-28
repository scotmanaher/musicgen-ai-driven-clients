@echo off
REM Activate conda env and run the MusicGen GUI

call "C:\Users\scotm\miniconda3\Scripts\activate.bat" audiocraft
cd /d C:\ai\audiocraft
python musicgen_gui.py