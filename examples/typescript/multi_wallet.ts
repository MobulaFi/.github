/**
 * Multi-Wallet Portfolio Aggregation with Mobula API
 *
 * This example shows how to aggregate multiple wallets into a unified
 * portfolio view, useful for tracking holdings across different addresses.
 *
 * Usage:
 *   export MOBULA_API_KEY="your-api-key"
 *   npx ts-node multi_wallet.ts wallet1,wallet2,wallet3
 */

const API_KEY = process.env.MOBULA_API_KEY || "";
const BASE_URL = "https://api.mobula.io/api/1";

// Example wallets for demo
const DEFAULT_WALLETS = [
  "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045", // Vitalik
  "0x220866B1A2219f40e72f5c628B65D54268cA3A9D", // Example wallet
];

interface Asset {
  id: number;
  name: string;
  symbol: string;
  logo: string;
  price: number;
}

interface PortfolioAsset {
  asset: Asset;
  token_balance: number;
  estimated_balance: number;
  allocation: number;
  price_change_24h: number;
  cross_chain_balances: Record<
    string,
    { balance: number; balanceRaw: string; chainId: string }
  >;
}

interface PortfolioResponse {
  data: {
    total_wallet_balance: number;
    wallets: string[];
    assets: PortfolioAsset[];
  };
}

interface AggregatedAsset {
  totalBalance: number;
  totalValue: number;
  wallets: string[];
  assetInfo: Asset | null;
}

/**
 * Fetch aggregated portfolio data for multiple wallet addresses.
 */
async function getMultiWalletPortfolio(
  wallets: string[]
): Promise<PortfolioResponse> {
  const walletParam = wallets.join(",");

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (API_KEY) {
    headers["Authorization"] = API_KEY;
  }

  const response = await fetch(
    `${BASE_URL}/wallet/portfolio?wallet=${walletParam}`,
    { headers }
  );

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`HTTP ${response.status}: ${error}`);
  }

  return response.json();
}

/**
 * Fetch individual portfolio data for each wallet.
 */
async function getIndividualPortfolios(
  wallets: string[]
): Promise<Map<string, PortfolioResponse | null>> {
  const portfolios = new Map<string, PortfolioResponse | null>();

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (API_KEY) {
    headers["Authorization"] = API_KEY;
  }

  for (const wallet of wallets) {
    try {
      const response = await fetch(
        `${BASE_URL}/wallet/portfolio?wallet=${wallet}`,
        { headers }
      );

      if (!response.ok) {
        console.warn(`Warning: Failed to fetch portfolio for ${wallet}`);
        portfolios.set(wallet, null);
        continue;
      }

      portfolios.set(wallet, await response.json());
    } catch (error) {
      console.warn(`Warning: Failed to fetch portfolio for ${wallet}: ${error}`);
      portfolios.set(wallet, null);
    }
  }

  return portfolios;
}

/**
 * Calculate total value per wallet from individual portfolios.
 */
function calculateWalletBreakdown(
  portfolios: Map<string, PortfolioResponse | null>
): Map<string, number> {
  const breakdown = new Map<string, number>();

  for (const [wallet, portfolio] of portfolios) {
    if (portfolio && portfolio.data) {
      breakdown.set(wallet, portfolio.data.total_wallet_balance || 0);
    } else {
      breakdown.set(wallet, 0);
    }
  }

  return breakdown;
}

/**
 * Aggregate holdings by asset across all wallets.
 */
function aggregateByAsset(
  portfolios: Map<string, PortfolioResponse | null>
): Map<string, AggregatedAsset> {
  const aggregated = new Map<string, AggregatedAsset>();

  for (const [wallet, portfolio] of portfolios) {
    if (!portfolio || !portfolio.data) continue;

    for (const asset of portfolio.data.assets || []) {
      const symbol = asset.asset?.symbol || "Unknown";

      if (!aggregated.has(symbol)) {
        aggregated.set(symbol, {
          totalBalance: 0,
          totalValue: 0,
          wallets: [],
          assetInfo: null,
        });
      }

      const current = aggregated.get(symbol)!;
      current.totalBalance += asset.token_balance || 0;
      current.totalValue += asset.estimated_balance || 0;
      current.wallets.push(wallet);

      if (!current.assetInfo) {
        current.assetInfo = asset.asset;
      }
    }
  }

  return aggregated;
}

/**
 * Format a number as USD currency.
 */
function formatUsd(amount: number): string {
  if (amount >= 1_000_000) {
    return `$${(amount / 1_000_000).toFixed(2)}M`;
  } else if (amount >= 1_000) {
    return `$${amount.toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;
  } else {
    return `$${amount.toFixed(2)}`;
  }
}

/**
 * Truncate an address for display.
 */
function truncateAddress(address: string, chars: number = 6): string {
  if (address.length <= chars * 2 + 3) {
    return address;
  }
  return `${address.slice(0, chars)}...${address.slice(-chars)}`;
}

/**
 * Display the multi-wallet portfolio summary.
 */
function displayMultiWalletPortfolio(
  aggregatedPortfolio: PortfolioResponse,
  individualPortfolios: Map<string, PortfolioResponse | null>
): void {
  const { data } = aggregatedPortfolio;
  const totalBalance = data.total_wallet_balance;
  const wallets = data.wallets;

  console.log("\n" + "=".repeat(80));
  console.log("MULTI-WALLET PORTFOLIO SUMMARY");
  console.log("=".repeat(80));
  console.log(`Total Wallets: ${wallets.length}`);
  console.log(`Total Portfolio Value: ${formatUsd(totalBalance)}`);
  console.log("=".repeat(80));

  // Per-wallet breakdown
  console.log("\n" + "-".repeat(80));
  console.log("WALLET BREAKDOWN");
  console.log("-".repeat(80));
  console.log(`${"Wallet".padEnd(45)} ${"Value".padEnd(15)} Share`);
  console.log("-".repeat(80));

  const walletValues = calculateWalletBreakdown(individualPortfolios);
  const sortedWallets = [...walletValues.entries()].sort(
    ([, a], [, b]) => b - a
  );

  for (const [wallet, value] of sortedWallets) {
    const share = totalBalance > 0 ? (value / totalBalance) * 100 : 0;
    console.log(
      `${truncateAddress(wallet, 18).padEnd(45)} ${formatUsd(value).padEnd(15)} ${share.toFixed(1)}%`
    );
  }

  // Asset aggregation
  console.log("\n" + "-".repeat(80));
  console.log("AGGREGATED HOLDINGS (by asset)");
  console.log("-".repeat(80));
  console.log(
    `${"Asset".padEnd(15)} ${"Total Balance".padEnd(20)} ${"Total Value".padEnd(15)} Wallets`
  );
  console.log("-".repeat(80));

  const assetAggregation = aggregateByAsset(individualPortfolios);
  const sortedAssets = [...assetAggregation.entries()].sort(
    ([, a], [, b]) => b.totalValue - a.totalValue
  );

  for (const [symbol, data] of sortedAssets.slice(0, 15)) {
    if (data.totalValue < 0.01) continue;

    const balanceStr =
      data.totalBalance < 1e6
        ? data.totalBalance.toFixed(4)
        : `${(data.totalBalance / 1e6).toFixed(2)}M`;
    const walletCount = new Set(data.wallets).size;

    console.log(
      `${symbol.padEnd(15)} ${balanceStr.padEnd(20)} ${formatUsd(data.totalValue).padEnd(15)} ${walletCount}`
    );
  }

  // Chain distribution
  console.log("\n" + "-".repeat(80));
  console.log("CHAIN DISTRIBUTION (all wallets)");
  console.log("-".repeat(80));

  const chainTotals: Record<string, number> = {};

  for (const asset of data.assets || []) {
    const crossChain = asset.cross_chain_balances || {};
    const price = asset.asset?.price || 0;

    for (const [chain, chainData] of Object.entries(crossChain)) {
      const balance = chainData.balance || 0;
      if (typeof price === "number") {
        chainTotals[chain] = (chainTotals[chain] || 0) + balance * price;
      }
    }
  }

  const sortedChains = Object.entries(chainTotals).sort(
    ([, a], [, b]) => b - a
  );

  for (const [chain, value] of sortedChains.slice(0, 10)) {
    if (value >= 0.01) {
      const percentage = totalBalance > 0 ? (value / totalBalance) * 100 : 0;
      console.log(
        `${chain.padEnd(20)} ${formatUsd(value).padEnd(15)} (${percentage.toFixed(1)}%)`
      );
    }
  }
}

/**
 * Main function to run the multi-wallet portfolio tracker.
 */
async function main(): Promise<void> {
  // Parse wallets from command line or use defaults
  let wallets: string[];
  if (process.argv[2]) {
    wallets = process.argv[2].split(",");
  } else {
    wallets = DEFAULT_WALLETS;
  }

  if (!API_KEY) {
    console.log("Warning: No API key set. Some features may be limited.");
    console.log("Set your API key with: export MOBULA_API_KEY='your-key'\n");
  }

  console.log(`Tracking ${wallets.length} wallet(s):`);
  for (const wallet of wallets) {
    console.log(`  - ${truncateAddress(wallet)}`);
  }

  try {
    // Fetch aggregated portfolio
    console.log("\nFetching aggregated portfolio...");
    const aggregated = await getMultiWalletPortfolio(wallets);

    // Fetch individual portfolios for breakdown
    console.log("Fetching individual wallet data...");
    const individual = await getIndividualPortfolios(wallets);

    displayMultiWalletPortfolio(aggregated, individual);
  } catch (error) {
    if (error instanceof Error) {
      console.error(`Error: ${error.message}`);
    }
    process.exit(1);
  }
}

main();
