while ($true) {
    Write-Host (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') -ForegroundColor Cyan "Starting backend..."
    py -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 >> backend_log.txt 2>&1
    Write-Host "Backend exited. Restarting in 5 seconds..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
}