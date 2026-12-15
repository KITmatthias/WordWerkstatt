@echo off
chcp 65001 >nul
title Word-Werkstatt
cd /d "%~dp0"

rem --- Python suchen ---------------------------------------------------------
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo.
  echo  Python ist nicht installiert.
  echo  Bitte Python 3.10 oder neuer von https://www.python.org/downloads/ installieren
  echo  und dabei "Add python.exe to PATH" anhaken. Danach diese Datei nochmal starten.
  echo.
  pause
  exit /b 1
)

rem --- Beim ersten Start: eigene Python-Umgebung anlegen ------------------------
if not exist ".venv\Scripts\python.exe" (
  echo Erster Start: richte die Word-Werkstatt ein, das dauert einen Moment ...
  %PY% -m venv .venv || goto fehler
  ".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
  ".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt || goto fehler
)

".venv\Scripts\python.exe" starten.py %*
pause
exit /b 0

:fehler
echo.
echo  Die Einrichtung hat nicht geklappt. Ist der PC mit dem Internet verbunden?
echo  Den Ordner ".venv" loeschen und nochmal versuchen.
pause
exit /b 1
