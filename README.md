# Chain Confusion Resolver

A comprehensive tool that takes a blockchain transaction hash and explains what happened in human-friendly, plain English terms.

## ✨ Features

- **Automatic Chain Detection**: Automatically detects which blockchain the transaction belongs to
- **Extended Chain Support**: Supports 13+ EVM-compatible chains including Ethereum, L2s, and other major networks
- **Comprehensive Transaction Analysis**: 
  - Identifies sender and receiver addresses
  - Shows ETH/native token movements
  - Detects ERC20 token transfers from event logs
  - Calculates gas fees accurately
  - Identifies contract interactions
  - Detects failed/reverted transactions
- **Human-Readable Explanations**: Plain text explanations that anyone can understand
- **One-Line Summaries**: Concise, plain-English summaries perfect for quick understanding
- **Multiple Interfaces**:
  - Command-line interface (CLI)
  - Web API (REST) for integration with Vibecode/Blink/Cursor AI
  - Web UI (HTML) for browser-based access
- **Export Options**: Copy to clipboard, export to .txt or .md files
- **Robust Error Handling**: User-friendly error messages without technical jargon
- **No API Keys Required**: Works using public RPC endpoints

## 🚀 Quick Start

**New to this? Start here:** See [START_HERE.md](START_HERE.md) for simple 3-step setup!

### Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Running the Application

**For VS Code Users (Recommended):**
1. Start API server: `python start_server.py` (or `python api_server.py`)
2. Right-click `web_ui.html` → "Open with Live Server"
3. Done! ✅

**For detailed instructions:** See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)

## 📖 Usage

### Command-Line Interface (CLI)

#### Interactive Mode

Run the script and enter a transaction hash when prompted:

```bash
python chain_resolver.py
```

#### Command-Line Mode

Pass the transaction hash as an argument:

```bash
python chain_resolver.py 0xabc123...
```

The CLI will:
- Validate the transaction hash
- Detect the chain automatically
- Fetch and analyze the transaction
- Display a detailed explanation
- Show a one-line summary
- Offer options to copy or export the results

### Web API Server

Start the REST API server for integration with other tools:

```bash
python api_server.py
```

The API will be available at `http://localhost:5000`

#### API Endpoints

- `GET /` - API documentation
- `GET /health` - Health check
- `POST /analyze` - Analyze transaction (JSON body: `{"tx_hash": "0x..."}`)
- `GET /analyze?tx_hash=0x...` - Analyze transaction (query parameter)

#### Example API Usage

```bash
# Using curl
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"tx_hash": "0x1234..."}'

# Using GET
curl "http://localhost:5000/analyze?tx_hash=0x1234..."
```

#### Example API Response

```json
{
  "success": true,
  "data": {
    "explanation": "Full detailed explanation...",
    "one_line_summary": "On Ethereum, Alice sent 1.5 ETH to Bob...",
    "chain": "Ethereum",
    "status": "success",
    "fee_eth": "0.003",
    "gas_used": 21000,
    "tokens_sent": [],
    "tokens_received": [],
    "tx_hash": "0x1234..."
  }
}
```

### Web UI

1. Start the API server: `python api_server.py`
2. Open `web_ui.html` in your web browser
3. Paste a transaction hash and click "Analyze Transaction"

The web UI provides:
- Clean, modern interface
- Real-time transaction analysis
- Copy to clipboard functionality
- Export to .txt or .md files
- Error handling with user-friendly messages

## 📋 Example Output

### Detailed Explanation

```
============================================================
TRANSACTION EXPLANATION
============================================================

Transaction succeeded on Ethereum.

You sent 1.2000 ETH from 0x1234...5678 to 0xabcd...ef01.

Tokens sent:
  • 1000.0000 USDC → 0xabcd...ef01

This transaction interacted with contract 0xabcd...ef01.

Gas fees paid: 0.0032 ETH (21,000 gas units used).

------------------------------------------------------------
WHAT THIS MEANS FOR YOU:
✓ Your 1.2000 ETH transfer completed successfully.
✓ You sent 1 token transfer(s).
✓ You paid 0.0032 ETH in gas fees.

============================================================
ONE-LINE SUMMARY
============================================================
This transaction succeeded on Ethereum: 0x1234...5678 sent 1.2000 ETH to 0xabcd...ef01 and sent 1000.0000 USDC with 0.0032 ETH in gas fees — everything completed successfully.
```

### One-Line Summary Format

> "On Ethereum, Alice sent 1.5 ETH to Bob. She also transferred 200 USDT to Charlie. The transaction used 0.003 ETH in gas and completed successfully. In short, Alice successfully paid Bob and sent the tokens without any issues."

## 🌐 Supported Chains

- **Ethereum Mainnet**
- **Layer 2 Solutions**:
  - Arbitrum
  - Optimism
  - Base
  - zkSync Era
  - Scroll
  - Linea
  - Mantle
- **Sidechains**:
  - Polygon
  - Gnosis Chain
- **Other EVM Chains**:
  - Binance Smart Chain (BSC)
  - Avalanche
  - Fantom

## 🔧 How It Works

1. **Hash Validation**: Validates the transaction hash format before processing
2. **Chain Detection**: Tries to fetch the transaction from multiple RPC endpoints to determine which chain it belongs to
3. **Transaction Fetching**: Uses public RPC endpoints to fetch:
   - Transaction details (sender, receiver, value, gas)
   - Transaction receipt (status, gas used, logs)
   - Event logs (for ERC20 token transfers)
4. **Analysis**: Parses the transaction data to extract:
   - Native token (ETH) movements
   - ERC20 token transfers from Transfer events
   - Contract interactions
   - Gas fees (including EIP-1559 support)
5. **Explanation Generation**: Creates human-readable explanations with:
   - Chain name
   - Transaction status
   - Token movements (sent/received)
   - Fees paid
   - One-line summary
   - User-friendly "what this means" section

## 🛡️ Error Handling

The tool provides clear, user-friendly error messages for:
- Invalid transaction hash format
- Network connection issues
- Transaction not found
- Chain detection failures
- RPC endpoint errors

All errors are displayed in plain English without technical stack traces.

## 🎯 Integration with Vibecode/Blink/Cursor AI

The web API is designed for easy integration with:
- **Vibecode**: Use the REST API endpoints
- **Blink/New**: Call the `/analyze` endpoint
- **Cursor AI**: Integrate via HTTP requests

The API returns JSON responses that can be easily parsed and displayed in any interface.

## 📤 Export Options

- **Copy to Clipboard**: One-click copy of the one-line summary
- **Export as TXT**: Save full explanation as plain text
- **Export as MD**: Save full explanation as Markdown

## ⚠️ Limitations

- Token symbols may show as "Unknown Token" without explorer API integration
- Complex DeFi interactions may not be fully explained (shows contract addresses instead)
- Very recent transactions might not be immediately available (wait a few seconds)
- Some chains may have slower RPC endpoints

## 🔑 Optional: Explorer API Integration

For enhanced token information (symbols, names), you can optionally add API keys to the `EXPLORER_APIS` dictionary in `chain_resolver.py`. However, the tool works fine without API keys using RPC endpoints only.

## 📝 License

MIT License - feel free to use and modify as needed.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add support for more chains
- Improve token detection
- Enhance error messages
- Add new features
