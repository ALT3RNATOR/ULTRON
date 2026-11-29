$connections = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
foreach ($connection in $connections) { Stop-Process -Id $connection.OwningProcess -Force }
Write-Host 'ULTRON dashboard stopped.'

