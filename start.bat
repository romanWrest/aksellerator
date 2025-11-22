@echo off
echo ================================================
echo AquaGuard - Zapusk
echo ================================================
echo.

REM Proverka Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker ne ustanovlen ili ne zapushchen
    echo.
    echo Ustanovite Docker Desktop:
    echo https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)

echo [OK] Docker najden
echo.

REM Proverka Docker Desktop
docker ps >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Desktop ne zapushchen
    echo.
    echo Zapustite Docker Desktop i poprobujte snova
    echo.
    pause
    exit /b 1
)

echo [OK] Docker rabotaet
echo.
echo Zapusk kontejnerov...
echo.

docker-compose up -d --build

if errorlevel 1 (
    echo.
    echo [ERROR] Oshibka zapuska
    pause
    exit /b 1
)

echo.
echo ================================================
echo USPESHNO ZAPUSHCHENO!
echo ================================================
echo.
echo Backend API:      http://localhost:8000
echo API Docs:         http://localhost:8000/docs
echo MongoDB:          mongodb://localhost:27017
echo Mongo Express:    http://localhost:8081
echo.
echo Ozhidajte ~30 sekund dlya inicializacii...
echo.
echo Dlya prosmotra logov:
echo   docker-compose logs -f
echo.
echo Dlya ostanovki:
echo   docker-compose down
echo.
echo ================================================

timeout /t 5
start http://localhost:8000/docs

pause
