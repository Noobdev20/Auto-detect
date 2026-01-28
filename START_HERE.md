# 🚀 Quick Start Guide - Chain Confusion Resolver

## ✅ Simple 3-Step Setup

### Step 1: Install Dependencies (One-time setup)

```bash
pip install -r requirements.txt
```

### Step 2: Start the API Server

**Option A: Using the startup script (Recommended)**
```bash
python start_server.py
```

**Option B: Manual start**
```bash
python api_server.py
```

You should see:
```
✅ API server started successfully!
```

### Step 3: Open the Web UI

**Option A: VS Code Live Server (Recommended)**
1. Right-click on `web_ui.html` in VS Code
2. Select "Open with Live Server"
3. The page will open in your browser (usually on port 5500 or 5501)
4. The UI will automatically connect to the API on port 5000

**Option B: Direct file open**
1. Simply double-click `web_ui.html` to open in your browser
2. The UI will connect to the API server

**Option C: Python HTTP server (if needed)**
```bash
# In a separate terminal
python -m http.server 8000
# Then open http://127.0.0.1:8000/web_ui.html
```

## 🎯 How It Works

- **API Server** runs on port **5000** (handles transaction analysis)
- **Web UI** can run on any port (5501, 8000, etc.) - it connects to the API
- The web UI automatically detects and connects to the API on port 5000

## 📋 Complete Example

```bash
# Terminal 1: Start API server
python start_server.py

# Terminal 2 (optional): If you want to use Python's HTTP server
python -m http.server 8000
# Then open http://127.0.0.1:8000/web_ui.html
```

**OR** just use VS Code Live Server:
1. Start API: `python start_server.py`
2. Right-click `web_ui.html` → "Open with Live Server"
3. Done! ✅

## 🔍 Troubleshooting

### Problem: "API Not Connected" error

**Solution:**
1. Make sure the API server is running: `python api_server.py`
2. Check the status indicator at the top of the web UI
3. Click "Check Connection" button to verify

### Problem: Port 5000 already in use

**Solution:**
```bash
# Find what's using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill the process or use a different port
# To use a different port, edit api_server.py and change port=5000
```

### Problem: VS Code Live Server on different port

**This is normal!** The web UI can run on any port (5501, 5500, etc.). It automatically connects to the API on port 5000. Just make sure:
1. API server is running on port 5000
2. Web UI shows "✅ API Connected" status

### Problem: CORS errors in browser console

**Solution:**
- Make sure `flask-cors` is installed: `pip install flask-cors`
- The API server should have CORS enabled (already configured)

## 📝 What Each File Does

- **`api_server.py`** - The backend API server (port 5000)
- **`web_ui.html`** - The frontend web interface (any port)
- **`chain_resolver.py`** - Core transaction analysis engine
- **`start_server.py`** - Convenience script to start the API server

## 🎨 Using the Web UI

1. **Enter Transaction Hash**: Paste a transaction hash (must start with `0x` and be 66 characters)
2. **Click "Analyze Transaction"** or press Enter
3. **View Results**: 
   - Full explanation appears below
   - One-line summary is highlighted
   - Status badge shows success/failure
4. **Actions Available**:
   - Copy Summary to clipboard
   - Export as TXT file
   - Export as MD file

## 💡 Pro Tips

- The API status indicator at the top shows connection status
- You can use the CLI version: `python chain_resolver.py 0x...`
- The API can be used programmatically: `curl http://127.0.0.1:5000/analyze?tx_hash=0x...`

## ❓ Still Having Issues?

1. Check that all dependencies are installed: `pip install -r requirements.txt`
2. Verify Python version: `python --version` (should be 3.7+)
3. Check API server logs for errors
4. Make sure port 5000 is not blocked by firewall
5. Try opening the API directly: http://127.0.0.1:5000/health

---

**Remember**: The web UI and API server are separate. The UI can run on any port, but the API must run on port 5000 (or you need to update the API_URL in web_ui.html).
