/**
 * Basic Portfolio Tracking with Mobula API
 *
 * This example demonstrates how to fetch and display a complete portfolio
 * overview including token balances, prices, and allocations across 50+ chains.
 *
 * Usage:
 *   export MOBULA_API_KEY="your-api-key"
 *   npx ts-node basic_portfolio.ts [wallet_address]
 */

const API_KEY = process.env.MOBULA_API_KEY || "";
const BASE_URL = "https://api.mobula.io/api/1";

// Default wallet for demo (Vitalik's wallet)
const DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";

interface Asset {
  id: number;
  name: string;
  symbol: string;
  logo: string;
  price: number;
  decimals: string[];
  contracts: string[];
  blockchains: string[];
}

interface CrossChainBalance {
  balance: number;
  balanceRaw: string;
  chainId: string;
  address: string;
}

interface PortfolioAsset {
  asset: Asset;
  token_balance: number;
  estimated_balance: number;
  allocation: number;
  price_change_24h: number;
  cross_chain_balances: Record<string, CrossChainBalance>;
  contracts_balances: Array<{
    address: string;
    balance: number;
    chainId: string;
  }>;
}

interface PortfolioData {
  total_wallet_balance: number;
  wallets: string[];
  assets: PortfolioAsset[];
}

interface PortfolioResponse {
  data: PortfolioData;
}

/**
 * Fetch portfolio data for a wallet address.
 */
async function getPortfolio(
  wallet: string,
  blockchains?: string
): Promise<PortfolioResponse> {
  const params = new URLSearchParams({ wallet });
  if (blockchains) {
    params.append("blockchains", blockchains);
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (API_KEY) {
    headers["Authorization"] = API_KEY;
  }

  const response = await fetch(`${BASE_URL}/wallet/portfolio?${params}`, {
    headers,
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`HTTP ${response.status}: ${error}`);
  }

  return response.json();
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
  } else if (amount >= 0.01) {
    return `$${amount.toFixed(2)}`;
  } else {
    return `$${amount.toFixed(6)}`;
  }
}

/**
 * Format token balance with appropriate precision.
 */
function formatTokenBalance(balance: number): string {
  if (balance >= 1_000_000) {
    return `${(balance / 1_000_000).toFixed(2)}M`;
  } else if (balance >= 1) {
    return balance.toFixed(4);
  } else {
    return balance.toFixed(8);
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
 * Display portfolio data in a formatted table.
 */
function displayPortfolio(portfolio: PortfolioResponse): void {
  const { data } = portfolio;
  const totalBalance = data.total_wallet_balance;
  const assets = data.assets;
  const wallets = data.wallets;

  console.log("\n" + "=".repeat(70));
  console.log("PORTFOLIO SUMMARY");
  console.log("=".repeat(70));
  console.log(
    `Wallets: ${wallets
      .slice(0, 3)
      .map((w) => truncateAddress(w))
      .join(", ")}${wallets.length > 3 ? "..." : ""}`
  );
  console.log(`Total Value: ${formatUsd(totalBalance)}`);
  console.log(`Total Assets: ${assets.length}`);
  console.log("=".repeat(70));

  // Sort assets by estimated balance (value)
  const sortedAssets = [...assets].sort(
    (a, b) => (b.estimated_balance || 0) - (a.estimated_balance || 0)
  );

  // Display top holdings
  console.log("\n" + "-".repeat(70));
  console.log(
    `${"Asset".padEnd(20)} ${"Balance".padEnd(20)} ${"Value".padEnd(15)} ${"24h %".padEnd(10)} Allocation`
  );
  console.log("-".repeat(70));

  for (const asset of sortedAssets.slice(0, 15)) {
    const name = (asset.asset?.symbol || "Unknown").slice(0, 18);
    const balance = asset.token_balance || 0;
    const value = asset.estimated_balance || 0;
    const change24h = asset.price_change_24h || 0;
    const allocation = asset.allocation || 0;

    // Skip dust amounts (less than $0.01)
    if (value < 0.01) continue;

    const changeStr = change24h ? `${change24h >= 0 ? "+" : ""}${change24h.toFixed(2)}%` : "N/A";

    console.log(
      `${name.padEnd(20)} ${formatTokenBalance(balance).padEnd(20)} ${formatUsd(value).padEnd(15)} ${changeStr.padEnd(10)} ${allocation.toFixed(2)}%`
    );
  }

  // Show chain distribution
  console.log("\n" + "-".repeat(70));
  console.log("CHAIN DISTRIBUTION");
  console.log("-".repeat(70));

  const chainTotals: Record<string, number> = {};

  for (const asset of assets) {
    const crossChain = asset.cross_chain_balances || {};
    const assetPrice = asset.asset?.price || 0;

    for (const [chain, chainData] of Object.entries(crossChain)) {
      const balance = chainData.balance || 0;
      const usdValue =
        typeof assetPrice === "number" ? balance * assetPrice : 0;
      chainTotals[chain] = (chainTotals[chain] || 0) + usdValue;
    }
  }

  // Sort chains by total value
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
 * Main function to run the portfolio tracker.
 */
async function main(): Promise<void> {
  const wallet = process.argv[2] || DEFAULT_WALLET;

  if (!API_KEY) {
    console.log("Warning: No API key set. Some features may be limited.");
    console.log("Set your API key with: export MOBULA_API_KEY='your-key'");
    console.log("Get a free key at: https://admin.mobula.io\n");
  }

  console.log(`Fetching portfolio for: ${wallet}`);

  try {
    const portfolio = await getPortfolio(wallet);
    displayPortfolio(portfolio);
  } catch (error) {
    if (error instanceof Error) {
      if (error.message.includes("429")) {
        console.error(
          "Error: Rate limit exceeded. Please wait or use an API key."
        );
      } else if (error.message.includes("400")) {
        console.error(`Error: Invalid wallet address: ${wallet}`);
      } else if (error.message.includes("401")) {
        console.error("Error: Invalid API key. Check your credentials.");
      } else {
        console.error(`Error: ${error.message}`);
      }
    } else {
      console.error("Unknown error occurred");
    }
    process.exit(1);
  }
}

main();
