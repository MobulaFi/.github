# Crypto Portfolio Tracking Cookbook

Track cryptocurrency portfolios across 50+ blockchains using the Mobula API. This cookbook provides practical examples for building portfolio tracking applications with real-time balance data, transaction history, and performance analytics.

<p align="center">
  <a href="https://mobula.io">
    <img alt="Mobula" src="https://i.imgur.com/AIE87S0.png" height="100">
  </a>
</p>

## What You'll Learn

- **Multi-Chain Portfolio Tracking**: Get real-time balances across Ethereum, Polygon, Arbitrum, Base, Solana, and 50+ other chains
- **Transaction History**: Fetch and analyze wallet transactions with USD values
- **Portfolio Performance**: Track historical portfolio value over time
- **Multi-Wallet Aggregation**: Combine multiple wallets into a unified portfolio view

## Supported Blockchains

Mobula supports 50+ blockchains including:

| EVM Chains | Non-EVM Chains |
|------------|----------------|
| Ethereum | Solana |
| Polygon | Bitcoin |
| Arbitrum | Sui |
| Optimism | Aptos |
| Base | TON |
| Avalanche | Tron |
| BNB Chain | Near |
| Fantom | Starknet |
| zkSync | Cosmos |
| Linea | And more... |

## Quick Start

### Prerequisites

- Get your free API key at [admin.mobula.io](https://admin.mobula.io)
- Python 3.8+ or Node.js 18+

### Installation

**Python:**
```bash
pip install -r requirements.txt
```

**TypeScript/JavaScript:**
```bash
npm install
```

### Basic Usage

**Python:**
```python
import requests

API_KEY = "your-api-key"
WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"

response = requests.get(
    f"https://api.mobula.io/api/1/wallet/portfolio?wallet={WALLET}",
    headers={"Authorization": API_KEY}
)
portfolio = response.json()
print(f"Total Balance: ${portfolio['data']['total_wallet_balance']:,.2f}")
```

**TypeScript:**
```typescript
const API_KEY = "your-api-key";
const WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";

const response = await fetch(
  `https://api.mobula.io/api/1/wallet/portfolio?wallet=${WALLET}`,
  { headers: { Authorization: API_KEY } }
);
const portfolio = await response.json();
console.log(`Total Balance: $${portfolio.data.total_wallet_balance.toLocaleString()}`);
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /wallet/portfolio` | Get current portfolio balances across all chains |
| `GET /wallet/transactions` | Fetch wallet transaction history |
| `GET /wallet/history` | Get historical portfolio value over time |
| `GET /wallet/nfts` | Retrieve NFT holdings |

## Examples

### 1. [Basic Portfolio Tracking](./examples/python/basic_portfolio.py)
Get a complete portfolio overview with token balances, prices, and allocations.

### 2. [Multi-Wallet Portfolio](./examples/python/multi_wallet.py)
Aggregate multiple wallets into a single unified portfolio view.

### 3. [Transaction History](./examples/python/transaction_history.py)
Fetch and analyze wallet transactions with filtering and pagination.

### 4. [Portfolio Performance](./examples/python/portfolio_history.py)
Track historical portfolio value and calculate performance metrics.

### 5. [Chain-Specific Balances](./examples/python/chain_specific.py)
Filter portfolio data by specific blockchains.

### TypeScript Examples
- [Basic Portfolio](./examples/typescript/basic_portfolio.ts)
- [Multi-Wallet Portfolio](./examples/typescript/multi_wallet.ts)
- [Transaction History](./examples/typescript/transaction_history.ts)

## Response Format

### Portfolio Response
```json
{
  "data": {
    "total_wallet_balance": 12345.67,
    "wallets": ["0x..."],
    "assets": [
      {
        "asset": {
          "name": "Ethereum",
          "symbol": "ETH",
          "logo": "https://...",
          "price": 2000.00
        },
        "token_balance": 5.5,
        "estimated_balance": 11000.00,
        "allocation": 45.5,
        "price_change_24h": -2.5,
        "cross_chain_balances": {
          "Ethereum": { "balance": 3.0 },
          "Arbitrum": { "balance": 2.5 }
        }
      }
    ]
  }
}
```

## Advanced Features

### Filtering by Blockchain
```python
# Get balances only on Ethereum and Polygon
response = requests.get(
    "https://api.mobula.io/api/1/wallet/portfolio",
    params={
        "wallet": WALLET,
        "blockchains": "Ethereum,Polygon"
    },
    headers={"Authorization": API_KEY}
)
```

### Caching for Performance
```python
# Enable caching for faster responses (useful for unchanged portfolios)
response = requests.get(
    "https://api.mobula.io/api/1/wallet/portfolio",
    params={
        "wallet": WALLET,
        "cache": "true"
    },
    headers={"Authorization": API_KEY}
)
```

### Portfolio History Time Ranges
```python
# Get 30-day portfolio history
response = requests.get(
    "https://api.mobula.io/api/1/wallet/history",
    params={
        "wallet": WALLET,
        "from": int((datetime.now() - timedelta(days=30)).timestamp() * 1000)
    },
    headers={"Authorization": API_KEY}
)
```

## Rate Limits

| Plan | Requests/Second | Daily Limit |
|------|-----------------|-------------|
| Free | 5 | 10,000 |
| Pro | 50 | 100,000 |
| Enterprise | Custom | Custom |

## Error Handling

```python
try:
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    if response.status_code == 429:
        print("Rate limit exceeded. Please wait before retrying.")
    elif response.status_code == 401:
        print("Invalid API key. Check your credentials.")
    else:
        print(f"HTTP error: {e}")
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
```

## Resources

- [Mobula API Documentation](https://docs.mobula.io)
- [Get API Key](https://admin.mobula.io)
- [API Status](https://status.mobula.io)
- [Discord Community](https://discord.gg/mobula)

## License

MIT License - See [LICENSE](./LICENSE) for details.
