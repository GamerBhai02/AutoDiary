@echo off
py -3 -c "import tkinter" || goto missing
where ollama >nul 2>&1 || goto missing
ollama pull qwen2.5:1.5b || goto failed
echo Ready. Double-click AutoDiary.cmd to start.
pause
exit /b 0
:missing
echo Install Python 3 with Tcl/Tk and the Python launcher, plus Ollama for Windows.
:failed
echo Check that Ollama is running and retry Setup.cmd.
pause
exit /b 1
