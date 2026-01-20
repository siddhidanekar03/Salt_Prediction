# PowerShell API Usage Guide

## ⚠️ Important: PowerShell Syntax

PowerShell uses **backticks (`)** for line continuation, NOT backslashes (`\`).

---

## 🚀 Quick PowerShell Commands

### Method 1: Using Invoke-RestMethod (Recommended)

#### 1. Health Check
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/health" -Method Get
```

#### 2. Get All Regions
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/regions" -Method Get
```

#### 3. Get Weather Forecast
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/weather/1" -Method Get
```

#### 4. Make Prediction (POST)
```powershell
$body = @{
    region_id = 1
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8001/predict" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

**One-liner version:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/predict" -Method Post -ContentType "application/json" -Body '{"region_id": 1}'
```

#### 5. Get History
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/history" -Method Get
```

---

### Method 2: Using curl.exe (Windows 10+)

If you want to use actual curl (not PowerShell alias):

#### 1. Health Check
```powershell
curl.exe http://localhost:8001/health
```

#### 2. Get Regions
```powershell
curl.exe http://localhost:8001/regions
```

#### 3. Get Weather
```powershell
curl.exe http://localhost:8001/weather/1
```

#### 4. Make Prediction
```powershell
curl.exe -X POST http://localhost:8001/predict `
    -H "Content-Type: application/json" `
    -d '{\"region_id\": 1}'
```

**Note:** Use backticks (`) for line continuation in PowerShell!

---

### Method 3: Using curl (PowerShell Alias - Not Recommended)

PowerShell's `curl` is an alias for `Invoke-WebRequest`, which returns HTML. Use `Invoke-RestMethod` instead for JSON.

---

## 📋 Complete PowerShell Examples

### Example 1: Get All Regions and Display
```powershell
$regions = Invoke-RestMethod -Uri "http://localhost:8001/regions"
$regions.regions | Format-Table id, name, latitude, longitude
```

### Example 2: Get Weather and Display Summary
```powershell
$weather = Invoke-RestMethod -Uri "http://localhost:8001/weather/1"
Write-Host "Region: $($weather.region_name)"
Write-Host "Summary: $($weather.forecast_summary)"
Write-Host "Warnings: $($weather.warnings.Count)"
```

### Example 3: Make Prediction and Show Result
```powershell
$body = @{ region_id = 1 } | ConvertTo-Json
$prediction = Invoke-RestMethod -Uri "http://localhost:8001/predict" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

Write-Host "Prediction: $($prediction.prediction_label)"
Write-Host "Probability: $([math]::Round($prediction.probability * 100, 2))%"
Write-Host "Confidence: $($prediction.confidence)"
```

### Example 4: Loop Through All Regions
```powershell
$regions = Invoke-RestMethod -Uri "http://localhost:8001/regions"

foreach ($region in $regions.regions) {
    Write-Host "`n=== $($region.name) ==="
    
    # Get weather
    $weather = Invoke-RestMethod -Uri "http://localhost:8001/weather/$($region.id)"
    Write-Host "Summary: $($weather.forecast_summary.Substring(0, [Math]::Min(100, $weather.forecast_summary.Length)))..."
    
    # Make prediction
    $body = @{ region_id = $region.id } | ConvertTo-Json
    $pred = Invoke-RestMethod -Uri "http://localhost:8001/predict" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body
    Write-Host "Prediction: $($pred.prediction_label) ($([math]::Round($pred.probability * 100, 2))%)"
}
```

---

## 🔧 Troubleshooting

### Error: "Unexpected token '\'"
**Problem:** Using backslash (`\`) instead of backtick (`` ` ``) for line continuation.

**Solution:** Use backticks:
```powershell
# ❌ Wrong
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json"

# ✅ Correct
Invoke-RestMethod -Uri "http://localhost:8001/predict" `
    -Method Post `
    -ContentType "application/json"
```

### Error: "Cannot bind parameter"
**Problem:** JSON body format issue.

**Solution:** Use `ConvertTo-Json`:
```powershell
# ✅ Correct way
$body = @{ region_id = 1 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8001/predict" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### Error: "The remote server returned an error"
**Problem:** Server not running or wrong URL.

**Solution:** Check server:
```powershell
# Test connection
try {
    Invoke-RestMethod -Uri "http://localhost:8001/health"
    Write-Host "✅ Server is running"
} catch {
    Write-Host "❌ Server is not running. Start it first!"
}
```

---

## 📝 Complete PowerShell Script

Save as `test_api.ps1`:

```powershell
# Salt Production Forecast API - PowerShell Test Script

$BASE_URL = "http://localhost:8001"

Write-Host "`n=== Testing Salt Production Forecast API ===" -ForegroundColor Cyan
Write-Host "Base URL: $BASE_URL`n"

# 1. Health Check
Write-Host "1. Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$BASE_URL/health"
    Write-Host "   ✅ Status: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
    exit
}

# 2. Get Regions
Write-Host "`n2. Getting Regions..." -ForegroundColor Yellow
try {
    $regions = Invoke-RestMethod -Uri "$BASE_URL/regions"
    Write-Host "   ✅ Found $($regions.regions.Count) regions" -ForegroundColor Green
    foreach ($region in $regions.regions) {
        Write-Host "      - [$($region.id)] $($region.name)"
    }
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

# 3. Get Weather
Write-Host "`n3. Getting Weather Forecast (Region 1)..." -ForegroundColor Yellow
try {
    $weather = Invoke-RestMethod -Uri "$BASE_URL/weather/1"
    Write-Host "   ✅ Region: $($weather.region_name)" -ForegroundColor Green
    Write-Host "   Summary: $($weather.forecast_summary.Substring(0, [Math]::Min(80, $weather.forecast_summary.Length)))..."
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

# 4. Make Prediction
Write-Host "`n4. Making Prediction (Region 1)..." -ForegroundColor Yellow
try {
    $body = @{ region_id = 1 } | ConvertTo-Json
    $prediction = Invoke-RestMethod -Uri "$BASE_URL/predict" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body
    Write-Host "   ✅ Prediction: $($prediction.prediction_label)" -ForegroundColor Green
    Write-Host "   Probability: $([math]::Round($prediction.probability * 100, 2))%"
    Write-Host "   Confidence: $($prediction.confidence)"
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

# 5. Get History
Write-Host "`n5. Getting Prediction History..." -ForegroundColor Yellow
try {
    $history = Invoke-RestMethod -Uri "$BASE_URL/history"
    Write-Host "   ✅ Total Predictions: $($history.predictions.Count)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Error: $_" -ForegroundColor Red
}

Write-Host "`n=== Test Complete ===" -ForegroundColor Cyan
Write-Host "API Docs: $BASE_URL/docs" -ForegroundColor Blue
```

Run with:
```powershell
.\test_api.ps1
```

---

## 🎯 Quick Reference

| Task | PowerShell Command |
|------|-------------------|
| Health Check | `Invoke-RestMethod -Uri "http://localhost:8001/health"` |
| Get Regions | `Invoke-RestMethod -Uri "http://localhost:8001/regions"` |
| Get Weather | `Invoke-RestMethod -Uri "http://localhost:8001/weather/1"` |
| Make Prediction | `Invoke-RestMethod -Uri "http://localhost:8001/predict" -Method Post -ContentType "application/json" -Body '{"region_id": 1}'` |
| Get History | `Invoke-RestMethod -Uri "http://localhost:8001/history"` |

---

## 💡 Tips

1. **Use `Invoke-RestMethod`** instead of `curl` alias for JSON APIs
2. **Use backticks (`` ` ``)** for line continuation, not backslashes (`\`)
3. **Use `ConvertTo-Json`** for complex JSON bodies
4. **Wrap URLs in quotes** to avoid parsing issues
5. **Use `curl.exe`** if you prefer Unix-style curl syntax

---

**Happy PowerShell API Testing! 🚀**
