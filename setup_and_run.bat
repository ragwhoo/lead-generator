@echo off
title GMap Scraper Launcher
cd /d "%~dp0"

echo Checking Playwright Chromium browser...
if not exist "%USERPROFILE%\AppData\Local\ms-playwright\chromium-*" (
    echo Browser not found. Installing Playwright Chromium...
    echo.
    echo If playwright is not installed, first run: pip install playwright
    echo.
    playwright install chromium
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo Installation failed. Please run manually:
        echo   playwright install chromium
        pause
        exit /b 1
    )
)

echo Launching GMap Scraper...
start "" "%~dp0dist\GMapScraper.exe"
