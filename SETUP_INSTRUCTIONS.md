# 📖 Complete Setup Instructions

## 🎯 The Problem You Had

You were confused because:
1. VS Code Live Server runs the HTML on port 5501 (or 5500)
2. The API server needs to run on port 5000
3. These are TWO SEPARATE servers that work together

## ✅ The Solution

**The web UI and API server are separate:**
- **Web UI** (web_ui.html) = Frontend (can run on any port: 5501, 8000, etc.)
- **API Server** (api_server.py) = Backend (must run on port 5000)

The web UI connects to the API server, so both need to be running.

## 🚀 Step-by-Step Instructions

### Method 1: Using VS Code Live Server (Easiest)

1. **Open Terminal in VS Code** (Terminal → New Terminal)

2. **Start the API Server:**
   ```bash
   python start_server.py
   ```
   OR
   ```bash
   python api_server.py
   ```
   
   You should see:
   ```
   ✅ API server started successfully!
   Starting server on http://localhost:5000
   ```

3. **Keep that terminal running** (don't close it!)

4. **In VS Code, right-click on `web_ui.html`**

5. **Select "Open with Live Server"**

6. **The browser will open** (usually on port 5500 or 5501)

7. **Check the status indicator** at the top of the page:
   - ✅ Green = API connected (ready to use!)
   - ❌ Red = API not connected (check step 2)

8. **Enter a transaction hash and click "Analyze Transaction"**

### Method 2: Using Python HTTP Server

1. **Terminal 1 - Start API Server:**
   ```bash
   python api_server.py
   ```

2. **Terminal 2 - Start Web Server:**
   ```bash
   python -m http.server 8000
   ```

3. **Open browser:**
   ```
   http://127.0.0.1:8000/web_ui.html
   ```

### Method 3: Direct File Open (Simplest)

1. **Start API Server:**
   ```bash
   python api_server.py
   ```

2. **Double-click `web_ui.html`** to open in your default browser

3. **Done!** The UI will connect to the API automatically

## 🔍 Understanding the Architecture

```
┌─────────────────┐         HTTP Request         ┌─────────────────┐
│   web_ui.html    │ ──────────────────────────> │  api_server.py  │
│  (Port 5501)    │                              │  (Port 5000)    │
│   (Frontend)     │ <────────────────────────── │   (Backend)     │
└─────────────────┘      JSON Response           └─────────────────┘
```

- **Frontend** (web_ui.html): What you see and interact with
- **Backend** (api_server.py): Does the actual transaction analysis
- They communicate via HTTP requests

## ✅ Verification Steps

1. **Check API is running:**
   Open: http://127.0.0.1:5000/health
   Should show: `{"status": "healthy", ...}`

2. **Check Web UI:**
   - Open web_ui.html
   - Look for status indicator at top
   - Should show "✅ API Connected"

3. **Test with a transaction:**
   - Enter a valid transaction hash
   - Click "Analyze Transaction"
   - Should see results appear

## 🐛 Common Issues & Fixes

### Issue: "API Not Connected" error

**Fix:**
```bash
# Make sure API server is running
python api_server.py

# Check if it's actually running
curl http://127.0.0.1:5000/health
```

### Issue: Port 5000 already in use

**Fix:**
```bash
# Find what's using port 5000
lsof -i :5000  # macOS
netstat -ano | findstr :5000  # Windows

# Kill the process or restart your computer
```

### Issue: CORS errors in browser console

**Fix:**
```bash
# Make sure flask-cors is installed
pip install flask-cors
```

### Issue: VS Code Live Server on different port

**This is normal!** The web UI can run on any port. Just make sure:
- API server is running on port 5000
- Status indicator shows "✅ API Connected"

## 📝 Quick Reference

| What | Command | Port |
|------|---------|------|
| API Server | `python api_server.py` | 5000 |
| Web UI (VS Code) | Right-click → Live Server | 5500/5501 |
| Web UI (Python) | `python -m http.server 8000` | 8000 |
| Health Check | http://127.0.0.1:5000/health | - |

## 🎯 Recommended Workflow

1. **Always start with the API server first:**
   ```bash
   python start_server.py
   ```

2. **Then open the web UI** (any method you prefer)

3. **Check the status indicator** to confirm connection

4. **Start analyzing transactions!**

## 💡 Pro Tips

- Keep the API server terminal window open while using the web UI
- The status indicator at the top of the web UI shows connection status
- You can use the CLI version: `python chain_resolver.py 0x...`
- The API can be used from command line: `curl http://127.0.0.1:5000/analyze?tx_hash=0x...`

---

**Remember:** Two servers, one purpose. The web UI (frontend) connects to the API server (backend) to analyze transactions.
