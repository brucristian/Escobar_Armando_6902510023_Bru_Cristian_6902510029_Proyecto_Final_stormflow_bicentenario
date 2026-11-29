@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto usar_python
set "LANZADOR=py -3"
goto preparar
:usar_python
where python >nul 2>nul
if errorlevel 1 goto sin_python
set "LANZADOR=python"
:preparar
if not exist ".venv\Scripts\python.exe" %LANZADOR% -m venv .venv
if errorlevel 1 goto error
if not exist ".venv\stormflow-listo" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto error
  type nul > ".venv\stormflow-listo"
)
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto error
exit /b 0
:sin_python
echo Instala Python 3.11 o posterior con Tkinter y vuelve a abrir este archivo.
:error
pause
exit /b 1
