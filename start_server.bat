@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo ============================================
echo   엑셀 온라인안분 변환기 - 로컬 서버 실행
echo ============================================
echo.
echo 브라우저에서 아래 주소로 접속하세요:
echo   http://localhost:8080
echo.
echo 같은 네트워크의 팀원은 아래 주소로 접속:
echo   http://[이 PC의 IP]:8080
echo.
echo 종료하려면 Ctrl+C 를 누르세요.
echo ============================================
echo.

start http://localhost:8080/index.html
python -m http.server 8080 2>nul
if %errorlevel% neq 0 (
    echo Python이 필요합니다. index.html을 더블클릭해서 사용하세요.
    pause
)
