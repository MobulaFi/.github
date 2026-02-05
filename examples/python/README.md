# Python Examples

This directory contains Python examples for crypto portfolio tracking using the Mobula API.

## Setup

1. Install dependencies:
```bash
pip install -r ../../requirements.txt
```

2. Set your API key:
```bash
export MOBULA_API_KEY="your-api-key"
```

Get a free API key at [admin.mobula.io](https://admin.mobula.io)

## Examples

### 1. Basic Portfolio (`basic_portfolio.py`)
Get a complete portfolio overview with token balances, prices, and allocations across all chains.

```bash
python basic_portfolio.py [wallet_address]
```

Features:
- Total portfolio value
- Asset breakdown with allocations
- 24h price changes
- Chain distribution

### 2. Multi-Wallet Portfolio (`multi_wallet.py`)
Aggregate multiple wallets into a unified portfolio view.

```bash
python multi_wallet.py wallet1,wallet2,wallet3
```

Features:
- Per-wallet value breakdown
- Asset aggregation across wallets
- Chain distribution for all wallets

### 3. Transaction History (`transaction_history.py`)
Fetch and analyze wallet transaction history.

```bash
python transaction_history.py [wallet_address] --limit 50 --type buy --chain Ethereum
```

Options:
- `--limit, -l`: Number of transactions (default: 50)
- `--type, -t`: Filter by transaction type (buy, sell, transfer, etc.)
- `--chain, -c`: Filter by blockchain
- `--export, -e`: Export to CSV file

### 4. Portfolio History (`portfolio_history.py`)
Track historical portfolio value and calculate performance metrics.

```bash
python portfolio_history.py [wallet_address] --days 30
```

Features:
- Historical value chart (ASCII)
- Performance metrics (return, ATH, drawdown)
- Volatility calculation

### 5. Chain-Specific Analysis (`chain_specific.py`)
Filter and analyze portfolio data for specific blockchains.

```bash
python chain_specific.py [wallet_address] --chains "Ethereum,Polygon"
python chain_specific.py --list-chains  # Show all supported chains
python chain_specific.py [wallet_address] --compare  # Chain comparison
```

## API Reference

All examples use these Mobula API endpoints:

| Endpoint | Description |
|----------|-------------|
| `GET /wallet/portfolio` | Current portfolio balances |
| `GET /wallet/transactions` | Transaction history |
| `GET /wallet/history` | Historical portfolio value |

Full documentation: [docs.mobula.io](https://docs.mobula.io)
