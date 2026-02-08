@echo off
REM SCLS Full Setup Script for Windows
REM Download this file to D:\ProjectsHome\ and double-click it.
REM It handles everything: clone, branch, ProjectHub registration, hooks.

echo ============================================================
echo  SCLS Full Setup
echo ============================================================
echo.

set "BASE_DIR=D:\ProjectsHome"
set "REPO_DIR=%BASE_DIR%\exo"
set "HUB_DIR=%BASE_DIR%\project-hub"

REM Step 0: Ensure base directory exists
if not exist "%BASE_DIR%" (
    echo Creating %BASE_DIR%...
    mkdir "%BASE_DIR%"
)

REM Step 1: Clone or update the exo repo
echo.
echo --- Setting up exo repository ---
if exist "%REPO_DIR%\.git" (
    echo Repo exists. Fetching latest...
    cd /d "%REPO_DIR%"
    git fetch origin claude/init-scls-uOi0s
    git checkout claude/init-scls-uOi0s
    git pull origin claude/init-scls-uOi0s
) else (
    echo Cloning exo repo...
    cd /d "%BASE_DIR%"
    git clone https://github.com/lance-fisher/exo.git
    cd /d "%REPO_DIR%"
    git checkout claude/init-scls-uOi0s
)
echo Repo ready: %REPO_DIR%

REM Step 2: Register in ProjectHub
echo.
echo --- Registering SCLS in ProjectHub ---
if exist "%HUB_DIR%" (
    echo Found ProjectHub at %HUB_DIR%
    python "%REPO_DIR%\tools\add_scls_to_projecthub.py"
) else (
    echo ProjectHub directory not found at %HUB_DIR%.
    echo Trying Scan-compatible approach...
    echo .projecthub.json is already in the repo root.
    echo Open ProjectHub and click Scan to detect SCLS.
)

REM Step 3: Install git post-merge hook
echo.
echo --- Installing git hooks ---
if not exist "%REPO_DIR%\.git\hooks" mkdir "%REPO_DIR%\.git\hooks"

(
echo #!/bin/sh
echo # Auto-registered by SCLS setup
echo # Runs tools/add_scls_to_projecthub.py after every git pull
echo python "$(git rev-parse --show-toplevel)/tools/add_scls_to_projecthub.py" 2^>/dev/null ^|^| true
) > "%REPO_DIR%\.git\hooks\post-merge"

echo Hook installed: .git/hooks/post-merge

REM Step 4: Copy desktop shortcut
echo.
echo --- Creating desktop shortcut ---
set "DESKTOP=%USERPROFILE%\Desktop"

(
echo @echo off
echo cd /d "%REPO_DIR%"
echo echo.
echo echo === SCLS PRE-FLIGHT ===
echo echo.
echo type memory\00_INDEX.md
echo echo.
echo echo === LAST SESSION ===
echo echo.
echo type memory\04_WORKLOG.md
echo echo.
echo echo === RECENT MISTAKES ===
echo echo.
echo type memory\02_MISTAKES.md
echo echo.
echo echo Ready. Open SESSION_START.md for full checklist.
echo echo.
echo cmd /k
) > "%DESKTOP%\SCLS Session.bat"

echo Desktop shortcut created: %DESKTOP%\SCLS Session.bat

REM Step 5: Confirm
echo.
echo ============================================================
echo  Setup complete.
echo.
echo  Repo:       %REPO_DIR%
echo  Branch:     claude/init-scls-uOi0s
echo  ProjectHub: Registration attempted
echo  Hook:       post-merge installed
echo  Desktop:    SCLS Session.bat created
echo.
echo  Next: Open ProjectHub and click Scan if SCLS is not visible.
echo ============================================================
pause
