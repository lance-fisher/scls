@echo off
REM SCLS Setup Script for Windows
REM Run once after cloning or pulling the branch.
REM Registers SCLS in ProjectHub and sets up git hooks.

echo ============================================================
echo  SCLS Setup
echo ============================================================
echo.

REM Detect repo root
set "REPO_DIR=%~dp0"
set "REPO_DIR=%REPO_DIR:~0,-1%"
echo Repo: %REPO_DIR%

REM Step 1: Register in ProjectHub
echo.
echo --- Registering in ProjectHub ---
python "%REPO_DIR%\tools\add_scls_to_projecthub.py"

REM Step 2: Install git post-merge hook (runs on every git pull)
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

REM Step 3: Confirm
echo.
echo ============================================================
echo  Setup complete.
echo  SCLS is registered in ProjectHub.
echo  Future pulls will auto-sync.
echo ============================================================
pause
