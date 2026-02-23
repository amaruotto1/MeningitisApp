$SERVICE_URL = "http://host.docker.internal:8080/"
$TOTAL_REQUESTS = 50000
$CONCURRENCY = 50
$OUTPUT_DIR = "stress_test_results"

if (!(Test-Path $OUTPUT_DIR)) { New-Item -ItemType Directory -Path $OUTPUT_DIR }

Write-Host ">>> Starting Automated Test Suite..." -ForegroundColor Cyan

function Collect-Metrics($phase) {
    Write-Host ">>> Collecting metrics for Phase: $phase..." -ForegroundColor Yellow
    kubectl top pods | Out-File -FilePath "$OUTPUT_DIR\pods_metrics_$phase.txt" -Append
    kubectl top nodes | Out-File -FilePath "$OUTPUT_DIR\nodes_metrics_$phase.txt" -Append
}

$job = Start-Job -ScriptBlock {
    param($dir)
    while($true) {
        kubectl top pods | Out-File -FilePath "$dir\pods_metrics_in_progress.txt" -Append
        kubectl top nodes | Out-File -FilePath "$dir\nodes_metrics_in_progress.txt" -Append
        Start-Sleep -Seconds 10
    }
} -ArgumentList (Get-Location).Path

Write-Host ">>> Starting Volume Test: $TOTAL_REQUESTS requests..." -ForegroundColor Green
docker run --rm jordi/ab -n $TOTAL_REQUESTS -c $CONCURRENCY -s 120 $SERVICE_URL | Out-File -FilePath "$OUTPUT_DIR\ab_results.txt"

Stop-Job $job
Remove-Job $job
Collect-Metrics "final"

Write-Host ">>> All tests completed. Check the '$OUTPUT_DIR' folder." -ForegroundColor Cyan