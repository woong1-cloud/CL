@echo off
chcp 65001 >nul
cd /d "%~dp0"

set DEPLOY_DIR=배포
if not exist "%DEPLOY_DIR%" mkdir "%DEPLOY_DIR%"

echo.
echo ============================================
echo   엑셀 온라인안분 변환기 - 배포 파일 준비
echo ============================================
echo.

copy /Y index.html "%DEPLOY_DIR%\" >nul
copy /Y "팀원_사용_가이드.md" "%DEPLOY_DIR%\" >nul
copy /Y README.md "%DEPLOY_DIR%\" >nul
copy /Y start_server.bat "%DEPLOY_DIR%\" >nul

echo 배포 폴더: %CD%\%DEPLOY_DIR%
echo.
echo 포함된 파일:
dir /B "%DEPLOY_DIR%"
echo.
echo 공유 방법: 위 폴더 전체를 공유드라이브/카톡/메일로 전달
echo 필수 파일: index.html
echo.
pause
