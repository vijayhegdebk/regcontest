@echo off
rem Start the RegContest final-review story demo (Windows).
rem Uses the Python of regcontest-vertical-slice\.venv when it exists, else "python" on PATH.
rem   start_demo.bat            start the server and open the browser
rem   start_demo.bat --check    run the whole story once and print PASS/FAIL
setlocal
cd /d "%~dp0"
set "PY=%~dp0..\..\regcontest-vertical-slice\.venv\Scripts\python.exe"
rem A zip unpacked one folder too deep: look one level further up as well.
if not exist "%PY%" set "PY=%~dp0..\..\..\regcontest-vertical-slice\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0run_demo.py" %*
if errorlevel 1 pause
endlocal
