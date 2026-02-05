/**
 * Transaction History Tracking with Mobula API
 *
 * This example demonstrates how to fetch, filter, and analyze wallet
 * transaction history including swaps, transfers, and other activities.
 *
 * Usage:
 *   export MOBULA_API_KEY="your-api-key"
 *   npx ts-node transaction_history.ts [wallet_address] [limit]
 */

const API_KEY = process.env.MOBULA_API_KEY || "";
const BASE_URL = "https://api.mobula.io/api/1";

// Default wallet for demo
const DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";

interface TransactionAsset {
  id: number;
  name: string;
  symbol: string;
  decimals: number;
  price: number;
  logo: string;
}

interface Transaction {
  id: string;
  timestamp: number;
  from: string;
  to: string;
  contract: string;
  hash: string;
  amount_usd: number;
  amount: number;
  block_number: number;
  type: string;
  blockchain: string;
  tx_cost: number;
  transaction: {
    hash: string;
    chainId: string;
    fees: string;
    feesUSD: number;
    date: string;
  };
  asset: TransactionAsset;
}

interface TransactionsResponse {
  data: {
    transactions: Transaction[];
  };
}

interface TransactionAnalysis {
  totalCount: number;
  totalFeesUsd: number;
  byType: Record<string, number>;
  byChain: Record<string, number>;
  totalVolumeUsd: number;
}

/**
 * Fetch transaction history for a wallet.
 */
async function getTransactions(
  wallet: string,
  limit: number = 50,
  offset: number = 0,
  txType?: string,
  blockchain?: string
): Promise<TransactionsResponse> {
  const params = new URLSearchParams({
    wallet,
    limit: Math.min(limit, 100).toString(),
    offset: offset.toString(),
  });

  if (txType) params.append("type", txType);
  if (blockchain) params.append("blockchain", blockchain);

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (API_KEY) {
    headers["Authorization"] = API_KEY;
  }

  const response = await fetch(
    `${BASE_URL}/wallet/transactions?${params}`,
    { headers }
  );

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`HTTP ${response.status}: ${error}`);
  }

  return response.json();
}

/**
 * Format timestamp to readable date.
 */
function formatTimestamp(ts: number): string {
  const date = new Date(ts);
  return date.toISOString().slice(0, 16).replace("T", " ");
}

/**
 * Format a number as USD currency.
 */
function formatUsd(amount: number | null | undefined): string {
  if (amount == null) return "N/A";
  if (Math.abs(amount) >= 1_000_000) {
    return `$${(amount / 1_000_000).toFixed(2)}M`;
  } else if (Math.abs(amount) >= 1) {
    return `$${amount.toFixed(2)}`;
  } else if (Math.abs(amount) >= 0.01) {
    return `$${amount.toFixed(2)}`;
  } else {
    return `$${amount.toFixed(6)}`;
  }
}

/**
 * Truncate a hash for display.
 */
function truncateHash(hash: string, chars: number = 8): string {
  if (hash.length <= chars * 2 + 3) return hash;
  return `${hash.slice(0, chars)}...${hash.slice(-chars)}`;
}

/**
 * Get transaction type label.
 */
function getTxTypeLabel(txType: string): string {
  const typeMap: Record<string, string> = {
    buy: "[BUY]",
    sell: "[SELL]",
    transfer: "[SEND]",
    receive: "[RECV]",
    swap: "[SWAP]",
    approve: "[APPR]",
    mint: "[MINT]",
    burn: "[BURN]",
    native: "[ETH]",
  };
  return typeMap[txType.toLowerCase()] || `[${txType.toUpperCase().slice(0, 4)}]`;
}

/**
 * Analyze transaction history for insights.
 */
function analyzeTransactions(transactions: Transaction[]): TransactionAnalysis {
  const analysis: TransactionAnalysis = {
    totalCount: transactions.length,
    totalFeesUsd: 0,
    byType: {},
    byChain: {},
    totalVolumeUsd: 0,
  };

  for (const tx of transactions) {
    // Sum fees
    const fees = tx.transaction?.feesUSD || 0;
    analysis.totalFeesUsd += fees;

    // Count by type
    const txType = tx.type || "unknown";
    analysis.byType[txType] = (analysis.byType[txType] || 0) + 1;

    // Count by chain
    const chain = tx.blockchain || "unknown";
    analysis.byChain[chain] = (analysis.byChain[chain] || 0) + 1;

    // Sum volume
    const amountUsd = tx.amount_usd || 0;
    analysis.totalVolumeUsd += Math.abs(amountUsd);
  }

  return analysis;
}

/**
 * Display transaction history in a formatted table.
 */
function displayTransactions(
  response: TransactionsResponse,
  analysis: TransactionAnalysis
): void {
  const transactions = response.data?.transactions || [];

  console.log("\n" + "=".repeat(100));
  console.log("TRANSACTION HISTORY");
  console.log("=".repeat(100));
  console.log(`Transactions found: ${analysis.totalCount}`);
  console.log(`Total fees paid: ${formatUsd(analysis.totalFeesUsd)}`);
  console.log(`Total volume: ${formatUsd(analysis.totalVolumeUsd)}`);
  console.log("=".repeat(100));

  // Transaction type breakdown
  console.log("\n" + "-".repeat(50));
  console.log("BY TRANSACTION TYPE");
  console.log("-".repeat(50));

  const sortedTypes = Object.entries(analysis.byType).sort(
    ([, a], [, b]) => b - a
  );
  for (const [txType, count] of sortedTypes) {
    console.log(`  ${txType.padEnd(15)} ${count} transactions`);
  }

  // Chain breakdown
  console.log("\n" + "-".repeat(50));
  console.log("BY BLOCKCHAIN");
  console.log("-".repeat(50));

  const sortedChains = Object.entries(analysis.byChain).sort(
    ([, a], [, b]) => b - a
  );
  for (const [chain, count] of sortedChains) {
    console.log(`  ${chain.padEnd(15)} ${count} transactions`);
  }

  // Transaction list
  console.log("\n" + "-".repeat(100));
  console.log(
    `${"Date".padEnd(18)} ${"Type".padEnd(8)} ${"Asset".padEnd(12)} ${"Amount".padEnd(18)} ${"Value".padEnd(12)} ${"Fee".padEnd(10)} ${"Chain".padEnd(12)} Hash`
  );
  console.log("-".repeat(100));

  for (const tx of transactions.slice(0, 30)) {
    const timestamp = tx.timestamp || 0;
    const txType = getTxTypeLabel(tx.type || "");
    const symbol = (tx.asset?.symbol || "???").slice(0, 10);

    const amount = tx.amount || 0;
    const amountStr =
      amount < 1e6 ? amount.toFixed(6) : `${(amount / 1e6).toFixed(2)}M`;

    const amountUsd = tx.amount_usd || 0;
    const feeUsd = tx.transaction?.feesUSD || 0;
    const chain = (tx.blockchain || "").slice(0, 10);
    const txHash = truncateHash(tx.hash || "", 6);

    console.log(
      `${formatTimestamp(timestamp).padEnd(18)} ${txType.padEnd(8)} ${symbol.padEnd(12)} ${amountStr.padEnd(18)} ${formatUsd(amountUsd).padEnd(12)} ${formatUsd(feeUsd).padEnd(10)} ${chain.padEnd(12)} ${txHash}`
    );
  }
}

/**
 * Main function to run the transaction history tracker.
 */
async function main(): Promise<void> {
  const wallet = process.argv[2] || DEFAULT_WALLET;
  const limit = parseInt(process.argv[3] || "50", 10);

  if (!API_KEY) {
    console.log("Warning: No API key set. Some features may be limited.");
    console.log("Set your API key with: export MOBULA_API_KEY='your-key'\n");
  }

  console.log(`Fetching transactions for: ${truncateHash(wallet, 10)}`);

  try {
    const response = await getTransactions(wallet, limit);
    const transactions = response.data?.transactions || [];
    const analysis = analyzeTransactions(transactions);
    displayTransactions(response, analysis);
  } catch (error) {
    if (error instanceof Error) {
      if (error.message.includes("429")) {
        console.error(
          "Error: Rate limit exceeded. Please use an API key."
        );
      } else {
        console.error(`Error: ${error.message}`);
      }
    }
    process.exit(1);
  }
}

main();
