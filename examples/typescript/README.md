# TypeScript Examples

This directory contains TypeScript examples for crypto portfolio tracking using the Mobula API.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Set your API key:
```bash
export MOBULA_API_KEY="your-api-key"
```

Get a free API key at [admin.mobula.io](https://admin.mobula.io)

## Examples

### 1. Basic Portfolio (`basic_portfolio.ts`)
Get a complete portfolio overview with token balances, prices, and allocations.

```bash
npx ts-node basic_portfolio.ts [wallet_address]
# or
npm run basic
```

Features:
- Total portfolio value
- Asset breakdown with allocations
- 24h price changes
- Chain distribution

### 2. Multi-Wallet Portfolio (`multi_wallet.ts`)
Aggregate multiple wallets into a unified portfolio view.

```bash
npx ts-node multi_wallet.ts wallet1,wallet2,wallet3
# or
npm run multi-wallet
```

Features:
- Per-wallet value breakdown
- Asset aggregation across wallets
- Chain distribution

### 3. Transaction History (`transaction_history.ts`)
Fetch and analyze wallet transaction history.

```bash
npx ts-node transaction_history.ts [wallet_address] [limit]
# or
npm run transactions
```

Features:
- Transaction breakdown by type
- Blockchain distribution
- Fee analysis
- Volume calculation

## Type Definitions

The examples include full TypeScript type definitions for the Mobula API responses:

```typescript
interface PortfolioAsset {
  asset: Asset;
  token_balance: number;
  estimated_balance: number;
  allocation: number;
  price_change_24h: number;
  cross_chain_balances: Record<string, CrossChainBalance>;
}

interface PortfolioResponse {
  data: {
    total_wallet_balance: number;
    wallets: string[];
    assets: PortfolioAsset[];
  };
}
```

## API Reference

All examples use these Mobula API endpoints:

| Endpoint | Description |
|----------|-------------|
| `GET /wallet/portfolio` | Current portfolio balances |
| `GET /wallet/transactions` | Transaction history |
| `GET /wallet/history` | Historical portfolio value |

Full documentation: [docs.mobula.io](https://docs.mobula.io)
