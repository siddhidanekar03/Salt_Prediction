# How to Start the Server

## 🚀 Quick Start Commands

### ⚠️ IMPORTANT: Use Backend Version for Frontend

**The root `main.py` does NOT have `/regions` endpoint!**  
**You MUST use the backend version for the frontend to work.**

### Option 1: Run from Backend Directory (Recommended - Full Version)

For the complete FastAPI application:

```powershell
# Navigate to backend directory
cd "C:\Users\Utsav.Khairnar\proj\Salt Prod 101\salt_production_forecast_app\backend"

# Start server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### Option 2: Run from Root Directory (Using Backend Module)

If you want to stay in root directory:

```powershell
# Navigate to project root directory
cd "C:\Users\Utsav.Khairnar\proj\Salt Prod 101\salt_production_forecast_app"

# Start server using backend module
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8001
```

### Option 3: Using Python Directly

```powershell
cd "C:\Users\Utsav.Khairnar\proj\Salt Prod 101\salt_production_forecast_app\backend"
python main.py
```

---

## 🔍 Why Root main.py Doesn't Work with Frontend

The root `main.py` only has:
- `/` - Root endpoint
- `/predict` - POST (requires API key)
- `/forecast` - POST (requires API key)

**Missing endpoints that frontend needs:**
- ❌ `/regions` - GET (frontend needs this!)
- ❌ `/weather/{id}` - GET
- ❌ `/history` - GET
- ❌ `/health` - GET

The backend `main.py` has ALL endpoints including `/regions` that the frontend requires.

---

## ⚠️ Common Errors and Fixes

### Error: "[Errno 11001] getaddrinfo failed"

**Problem:** Incomplete or incorrect host address.

**Solution:** Use complete host address:
```powershell
# ✅ Correct
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001

# ✅ Alternative (localhost only)
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8001

# ❌ Wrong (incomplete)
python -m uvicorn main:app --reload --host 0.0.0.
```

### Error: "No module named 'main'"

**Problem:** Wrong directory or module path.

**Solution:** 
- Make sure you're in the correct directory
- Or use full module path: `backend.main:app`

```powershell
# From root directory, use:
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8001
```

### Error: "Port already in use"

**Problem:** Port 8001 is already occupied.

**Solution:** Use a different port:
```powershell
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8002
```

---

## 📋 Complete Startup Script

Save as `start_server.ps1`:

```powershell
# Salt Production Forecast API - Server Startup Script

Write-Host "Starting Salt Production Forecast API Server..." -ForegroundColor Cyan

# Check if we're in the right directory
$currentDir = Get-Location
Write-Host "Current directory: $currentDir" -ForegroundColor Yellow

# Try to start server
try {
    Write-Host "`nStarting server on http://0.0.0.0:8001..." -ForegroundColor Green
    
    # Option 1: From backend directory
    if (Test-Path "backend\main.py") {
        Set-Location backend
        Write-Host "Running from backend directory..." -ForegroundColor Yellow
        python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
    }
    # Option 2: From root directory
    elseif (Test-Path "main.py") {
        Write-Host "Running from root directory..." -ForegroundColor Yellow
        python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
    }
    else {
        Write-Host "❌ Error: Could not find main.py" -ForegroundColor Red
        Write-Host "Please run this script from the project root directory" -ForegroundColor Red
    }
} catch {
    Write-Host "`n❌ Error starting server: $_" -ForegroundColor Red
    Write-Host "`nTroubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Make sure Python is installed: python --version" -ForegroundColor White
    Write-Host "2. Install dependencies: pip install -r requirements.txt" -ForegroundColor White
    Write-Host "3. Check if port 8001 is available" -ForegroundColor White
}
```

Run with:
```powershell
.\start_server.ps1
```

---

## ✅ Verify Server is Running

After starting the server, test it:

```powershell
# In a new PowerShell window
Invoke-RestMethod -Uri "http://localhost:8001/health"
```

You should see:
```json
{
  "status": "healthy",
  "service": "Salt Production Forecast API"
}
```

---

## 🌐 Access Points

Once server is running:

- **API Root**: http://localhost:8001/
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc
- **Health Check**: http://localhost:8001/health

---

## 🔧 Troubleshooting Checklist

1. ✅ **Python installed?**
   ```powershell
   python --version
   ```

2. ✅ **Dependencies installed?**
   ```powershell
   pip install -r requirements.txt
   ```

3. ✅ **Correct directory?**
   ```powershell
   # Should see main.py or backend/main.py
   ls
   ```

4. ✅ **Port available?**
   ```powershell
   # Check if port is in use
   netstat -ano | findstr :8001
   ```

5. ✅ **Virtual environment activated?**
   ```powershell
   # If using venv
   .\venv\Scripts\Activate.ps1
   ```

---

**Happy Server Starting! 🚀**
