# Binance Futures Testnet Trading Bot

A CLI + Web UI trading bot for placing Market, Limit, and Stop-Market orders on the **Binance Futures Testnet (USDT-M)**. Built with Python, Typer, Pydantic v2, and Streamlit.

> ⚠️ **Testnet Only** — This bot is configured exclusively for `testnet.binancefuture.com`. No real funds are involved. Never use real API keys with this bot.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py        # Exports BinanceClient, place_order, OrderRequest
│   ├── client.py          # Binance REST API wrapper (HMAC signing, requests)
│   ├── orders.py          # Order placement logic + formatted console output
│   ├── validators.py      # Pydantic v2 input validation model
│   └── logging_config.py  # Logging setup (file + console handlers)
├── ui/
│   ├── app.py             # Streamlit web UI entry point
│   └── components.py      # Reusable UI components
├── cli.py                 # Typer CLI entry point
├── .env.example           # Template for API credentials
├── .gitignore             # Excludes .env and log files
├── README.md              # This file
├── requirements.txt       # Pinned dependencies
└── logs/
    └── .gitkeep           # Keeps logs/ tracked in git; .log files are ignored
```

---

## Prerequisites

- Python 3.10+
- pip
- git

---

## Setup Steps

**1. Clone the repo**

```bash
git clone <your-repo-url>
cd trading_bot
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

```bash
cp .env.example .env
```

**5. Get Testnet API Keys**

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in or register with a GitHub account
3. Navigate to **API Key** in the top-right menu
4. Click **Generate Key** — copy both the API Key and Secret immediately (the secret is shown only once)
5. No IP whitelist is required for testnet

**6. Fill in `.env`**

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## Usage — CLI Commands

### MARKET BUY

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### LIMIT SELL

```bash
python cli.py place-order --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 99000
```

### STOP_MARKET BUY

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --order-type STOP_MARKET --quantity 0.001 --stop-price 95000
```

### Help

```bash
python cli.py --help
python cli.py place-order --help
```

---

## Usage — Web UI

```bash
streamlit run ui/app.py
```

Opens at `http://localhost:8501`. Features:
- Order form with dropdowns for type/side
- Live account balance and open positions (sidebar)
- Order history for the current session
- Full API response viewer

---

## Sample Console Output

### MARKET BUY

```
╔══════════════════════════════╗
║    ORDER REQUEST SUMMARY     ║
╠══════════════════════════════╣
║  Symbol    : BTCUSDT         ║
║  Side      : BUY             ║
║  Type      : MARKET          ║
║  Quantity  : 0.001           ║
╚══════════════════════════════╝

✅ Order Placed Successfully!
┌───────────────────────────────────┐
│  Order ID     : 3847291038        │
│  Status       : FILLED            │
│  Executed Qty : 0.001             │
│  Avg Price    : 62345.10          │
└───────────────────────────────────┘
```

### LIMIT SELL

```
╔══════════════════════════════╗
║    ORDER REQUEST SUMMARY     ║
╠══════════════════════════════╣
║  Symbol    : BTCUSDT         ║
║  Side      : SELL            ║
║  Type      : LIMIT           ║
║  Quantity  : 0.001           ║
║  Price     : 99000.00        ║
╚══════════════════════════════╝

✅ Order Placed Successfully!
┌───────────────────────────────────┐
│  Order ID     : 3847291099        │
│  Status       : NEW               │
│  Executed Qty : 0.000             │
│  Avg Price    : 0.00              │
└───────────────────────────────────┘
```

---

## Sample Log Output (`logs/trading_bot.log`)

```
2024-06-01 12:00:01,234 | INFO     | bot.orders | Placing MARKET BUY order for 0.001 BTCUSDT
2024-06-01 12:00:01,235 | DEBUG    | bot.client | POST /fapi/v1/order | params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001, 'timestamp': 1717243201234}
2024-06-01 12:00:01,891 | DEBUG    | bot.client | Response: {'orderId': 3847291038, 'symbol': 'BTCUSDT', 'status': 'FILLED', ...}
2024-06-01 12:00:01,892 | INFO     | bot.orders | Order placed | ID: 3847291038 | Status: FILLED
2024-06-01 12:05:14,001 | INFO     | bot.orders | Placing LIMIT SELL order for 0.001 BTCUSDT
2024-06-01 12:05:14,002 | DEBUG    | bot.client | POST /fapi/v1/order | params: {'symbol': 'BTCUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': 0.001, 'timeInForce': 'GTC', 'price': 99000.0, 'timestamp': 1717243514001}
2024-06-01 12:05:14,654 | DEBUG    | bot.client | Response: {'orderId': 3847291099, 'symbol': 'BTCUSDT', 'status': 'NEW', ...}
2024-06-01 12:05:14,655 | INFO     | bot.orders | Order placed | ID: 3847291099 | Status: NEW
```

---

## Error Handling

| Scenario | What you'll see |
|---|---|
| Missing API key/secret in `.env` | `❌ Configuration Error: BINANCE_API_KEY is missing...` |
| Invalid symbol | `❌ Order Failed: [HTTP 400] Binance Error -1121: Invalid symbol.` |
| Missing price for LIMIT order | `❌ Validation Error: • order_type -> price: price is required for LIMIT orders` |
| Network timeout | `❌ API Error: Request timed out after 10 seconds.` |
| Invalid side value | `❌ Validation Error: • side: side must be BUY or SELL` |
| Quantity <= 0 | `❌ Validation Error: • quantity: quantity must be greater than 0` |
| Price set on MARKET order | `❌ Validation Error: • order_type: price should not be set for MARKET orders` |

---

## Assumptions

- Futures contract type is USDT-M (linear perpetuals) only
- `timeInForce` is hardcoded to `GTC` for all LIMIT orders
- Quantity precision is not enforced client-side — Binance will return an error if the precision is wrong for the symbol
- The bot does not manage open orders, cancel orders, or stream live prices — it is a single-shot order placer
- Testnet credentials are separate from mainnet; the BASE_URL is hardcoded to the testnet endpoint
- The Streamlit UI session history is in-memory only and resets on page refresh
