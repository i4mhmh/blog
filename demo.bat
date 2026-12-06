@echo off
setlocal

:: Config
set TARGET_DIR=public
set COMMIT_MSG=1
set GIT_PASSWORD=123

echo [START] Auto push process...

:: 1. Check and CD
if not exist "%TARGET_DIR%" (
    echo [ERROR] Directory '%TARGET_DIR%' not found!
    pause
    exit /b 1
)

cd /d "%TARGET_DIR%"
if errorlevel 1 (
    echo [ERROR] Cannot enter directory!
    pause
    exit /b 1
)

:: 2. Git Add
echo [STEP 1] Running: git add .
git add .

:: 3. Git Commit
echo [STEP 2] Running: git commit -m "%COMMIT_MSG%"
git commit -m "%COMMIT_MSG%"
if errorlevel 1 (
    echo [WARN] No changes to commit or commit failed. Continuing...
)

:: 4. Git Push
echo [STEP 3] Running: git push (trying auto password)
:: Note: If this hangs, it means Git blocked the pipe. Use 'git config --global credential.helper wincred' instead.
echo %GIT_PASSWORD% | git push

if errorlevel 0 (
    echo [SUCCESS] Push completed!
) else (
    echo [FAIL] Push failed. Check password or permissions.
)

cd ..
echo [END] Process finished.
pause