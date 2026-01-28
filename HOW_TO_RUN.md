# 🎯 How to Run - Simple Guide

## The Confusion Explained

You were seeing:
- VS Code Live Server on port **5501** (for the web UI)
- API server needs to run on port **5000** (for the backend)
- These are **TWO DIFFERENT SERVERS** that work together

## ✅ Correct Way to Run

### Step 1: Start the API Server

Open a terminal and run:
```bash
python start_server.py
```

**OR**
```bash
python api_server.py
```

You should see:
```
✅ API server started successfully!
Starting server on http://localhost:5000
```

**Keep this terminal open!** The API server must keep running.

### Step 2: Open the Web UI

**Option A: VS Code Live Server (Easiest)**
1. Right-click on `web_ui.html` in VS Code
2. Click "Open with Live Server"
3. Browser opens (port 5501 or 5500 - that's fine!)

**Option B: Direct File Open**
1. Double-click `web_ui.html`
2. Opens in your default browser

**Option C: Python HTTP Server**
```bash
# In a NEW terminal (keep API server running in first terminal)
python -m http.server 8000
# Then open: http://127.0.0.1:8000/web_ui.html
```

### Step 3: Verify Connection

Look at the top of the web page:
- ✅ **Green "API Connected"** = Ready to use!
- ❌ **Red "API Not Connected"** = Check Step 1

### Step 4: Use It!

1. Enter a transaction hash (must start with `0x` and be 66 characters)
2. Click "Analyze Transaction"
3. View results!

## 🔍 Visual Guide

```
Terminal 1 (API Server):
┌─────────────────────────────────┐
│ $ python api_server.py          │
│ ✅ API server started!          │
│ Running on http://127.0.0.1:5000│
│ [Keep this running]             │
└─────────────────────────────────┘

VS Code / Browser (Web UI):
┌─────────────────────────────────┐
│ 🔗 Chain Confusion Resolver     │
│ ✅ API Connected (port 5000)     │ ← Check this!
│                                 │
│ [Transaction Hash Input]        │
│ [Analyze Button]                │
└─────────────────────────────────┘
```

## ❌ Common Mistakes

1. **Only opening web_ui.html without starting API server**
   - Fix: Always start `python api_server.py` first

2. **Closing the API server terminal**
   - Fix: Keep it open while using the web UI

3. **Thinking both need same port**
   - Fix: They're separate! Web UI can be on any port, API must be on 5000

## ✅ Quick Checklist

- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] API server running: `python api_server.py` (terminal shows it's running)
- [ ] Web UI opened (VS Code Live Server or browser)
- [ ] Status shows "✅ API Connected"
- [ ] Ready to analyze transactions!

## 🆘 Still Not Working?

1. **Check API is running:**
   - Open: http://127.0.0.1:5000/health
   - Should show JSON with "status": "healthy"

2. **Check browser console:**
   - Press F12 → Console tab
   - Look for errors

3. **Verify ports:**
   - API: http://127.0.0.1:5000/health
   - Web UI: Check the URL in browser (can be any port)

4. **Restart everything:**
   - Stop API server (Ctrl+C)
   - Restart: `python api_server.py`
   - Refresh web UI page

---

**Remember:** Two servers, one purpose. API (port 5000) + Web UI (any port) = Working application!
