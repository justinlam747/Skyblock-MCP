@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
    echo Start Docker Desktop with Linux containers, then try again.
    pause
    exit /b 1
)
docker compose build bridge || goto failed
docker compose run --rm setup %* || goto failed
if /I "%~1"=="--replace" (
    docker compose down || goto failed
)
echo Starting SkyBlock. The first run can take several minutes.
docker compose up -d --wait --wait-timeout 480 || goto failed
echo Ready. Open https://chatgpt.com/plugins and choose + ^> Add custom MCP server ^> Tunnel.
echo Select your tunnel, choose No authentication, then create and install your plugin.
echo You can close this window. Keep Docker running. To stop, run docker compose down.
pause
exit /b 0

:failed
echo Setup did not finish. Check the messages above.
echo To see service errors run docker compose logs --tail 15 bridge tunnel
echo To change your saved details run start.cmd --replace
pause
exit /b 1
