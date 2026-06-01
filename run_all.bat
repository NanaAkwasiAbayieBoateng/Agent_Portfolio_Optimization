@echo off
TITLE Sovereign Portfolio OS Launcher

:: ==========================================
:: 1. SET GLOBAL ENV VARIABLES (System-Wide for this Session)
:: ==========================================
echo [STATUS] Configuring environment parameters...
set OLLAMA_NUM_PARALLEL=5
set OLLAMA_MAX_QUEUE=512
set AGENT_API_KEY=f52ac7c38d323f482a846f4d91358622e721221d2f6f24a3ae429dc005ff4319

:: ==========================================
:: 2. VERIFY / DOWNLOAD MODEL SILENTLY
:: ==========================================
echo [STATUS] Checking local Ollama model registration...
call ollama pull llama3.1

:: ==========================================
:: 3. LAUNCH OLLAMA BACKEND IN A BACKGROUND WINDOW
:: ==========================================
echo [STATUS] Launching Ollama model server daemon...
:: 'start /min' boots Ollama minimized so it doesn't clutter your desktop workspace
start "Ollama Engine Server" /min ollama serve

:: Give the local Ollama engine 3 seconds to warm up and bind to port 11434
timeout /t 3 /nobreak >nul

:: ==========================================
:: 4. LAUNCH WEB INTERFACE GATEWAY (FASTAPI)
:: ==========================================
echo [STATUS] Orchestrating local SQLite contexts...
echo [STATUS] Deploying application gateway...
echo -------------------------------------------------------------
echo  PORTFOLIO RUNNING CORE: Active at http://127.0.0.1:8000/
echo  Close this terminal window to shut down both systems.
echo -------------------------------------------------------------

:: This will occupy your active main window and output the live Python logs
uvicorn app:app --host 127.0.0.1 --port 8000 --reload

pause