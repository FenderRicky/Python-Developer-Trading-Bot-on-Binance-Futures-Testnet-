# Trading Bot — Binance Futures Testnet (USDT-M)

A lightweight Python CLI that places **Market**, **Limit**, and **Stop-Market** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com), with structured logging, clean error handling, and a separated client/CLI architecture.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API wrapper (signing, HTTP, errors)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation with descriptive errors
│   └── logging_config.py  # File + console logging setup
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created; one log file per day
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Register on Binance Futures Testnet

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in / register (GitHub login works)
3. Navigate to **API Management** → generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set credentials as environment variables

**Linux / macOS:**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_secret_key_here"
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY="your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET="your_secret_key_here"
```

---

## How to Run

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

### Place a STOP_MARKET order *(bonus)*

```bash
python cli.py --symbol ETHUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 2000
```

### View all options

```bash
python cli.py --help
```

---

## CLI Arguments

| Argument       | Required | Description                                      |
|----------------|----------|--------------------------------------------------|
| `--symbol`     | ✅       | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`)         |
| `--side`       | ✅       | `BUY` or `SELL`                                  |
| `--type`       | ✅       | `MARKET`, `LIMIT`, or `STOP_MARKET`              |
| `--quantity`   | ✅       | Order quantity (positive float)                  |
| `--price`      | ⚠️       | Required for `LIMIT` orders                      |
| `--stop-price` | ⚠️       | Required for `STOP_MARKET` orders                |

---

## Sample Output

```
────────────────────────────────────────────────
  ORDER REQUEST
────────────────────────────────────────────────
  Symbol    : BTCUSDT
  Side      : BUY
  Type      : MARKET
  Quantity  : 0.001
────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────
  Order ID   : 3152907791
  Client ID  : web_xxxxxx
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Status     : FILLED
  Exec Qty   : 0.001
  Avg Price  : 43521.30
────────────────────────────────────────────────
  ✅  Order placed successfully!
────────────────────────────────────────────────
```

---

## Logs

Logs are auto-saved to `logs/trading_bot_YYYYMMDD.log`.

- **Console:** INFO level (clean output)
- **File:** DEBUG level (full request/response detail, errors, timestamps)

Sample log entries:
```
2025-06-08 10:23:11 | INFO     | cli    | CLI invoked | symbol=BTCUSDT side=BUY type=MARKET qty=0.001
2025-06-08 10:23:11 | INFO     | client | Placing MARKET BUY order | symbol=BTCUSDT qty=0.001
2025-06-08 10:23:11 | DEBUG    | client | REQUEST  POST https://testnet.binancefuture.com/fapi/v1/order | params={...}
2025-06-08 10:23:12 | DEBUG    | client | RESPONSE 200 | {...}
2025-06-08 10:23:12 | INFO     | orders | Order placed successfully | orderId=3152907791 status=FILLED
```

---

## Assumptions

- Credentials are passed via environment variables (not hardcoded for security)
- Testnet only — base URL is hardcoded to `https://testnet.binancefuture.com`
- Minimum quantity and price precision must satisfy Binance symbol filters (e.g. BTC lot size ≥ 0.001)
- `LIMIT` orders use `timeInForce=GTC` (Good Till Cancelled) by default
- No position mode changes are made — account must be in **One-way mode** (testnet default)

---

## Bonus Feature

`STOP_MARKET` order type is implemented as the bonus third order type.
