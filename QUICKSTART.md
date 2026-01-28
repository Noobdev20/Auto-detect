# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Choose Your Interface

#### Option A: Command Line (Simplest)

```bash
python chain_resolver.py 0xYOUR_TX_HASH_HERE
```

#### Option B: Web API (For Integration)

```bash
# Terminal 1: Start the API server
python api_server.py

# Terminal 2: Make a request
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"tx_hash": "0xYOUR_TX_HASH_HERE"}'
```

#### Option C: Web UI (Browser-Based)

1. Start the API server: `python api_server.py`
2. Open `web_ui.html` in your browser
3. Paste a transaction hash and click "Analyze"

### Step 3: Get Your Explanation!

The tool will automatically:
- ✅ Detect which chain the transaction is on
- ✅ Fetch all transaction details
- ✅ Generate a human-readable explanation
- ✅ Provide a one-line summary

## 📝 Example

```bash
python chain_resolver.py 0x1234567890abcdef...
```

Output:
```
============================================================
Chain Confusion Resolver
============================================================

Analyzing transaction: 0x1234...

🔍 Detecting chain...
✓ Detected chain: Ethereum

📡 Fetching transaction details...
✓ Transaction details fetched successfully

============================================================
TRANSACTION EXPLANATION
============================================================
...
```

## 🎯 Common Use Cases

### For Developers (API Integration)

```python
import requests

response = requests.post('http://localhost:5000/analyze', json={
    'tx_hash': '0x...'
})
data = response.json()
print(data['data']['one_line_summary'])
```

### For End Users (CLI)

Just run the script with any transaction hash - it handles everything automatically!

### For Web Integration

Use the provided `web_ui.html` or integrate the API into your own frontend.

## ❓ Troubleshooting

**Problem**: "Could not detect chain"
- **Solution**: Verify the transaction hash is correct and exists on a supported chain

**Problem**: "Connection error" in web UI
- **Solution**: Make sure `api_server.py` is running on port 5000

**Problem**: "Transaction not found"
- **Solution**: Wait a few seconds if the transaction is very recent, or verify the hash

## 🔗 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out the API endpoints at `http://localhost:5000/` when the server is running
- Customize the tool by modifying `chain_resolver.py`
