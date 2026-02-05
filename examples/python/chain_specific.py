"""
Chain-Specific Portfolio Tracking with Mobula API

This example demonstrates how to filter and analyze portfolio data
for specific blockchains, useful for chain-focused analysis.

Usage:
    export MOBULA_API_KEY="your-api-key"
    python chain_specific.py [wallet_address] --chains "Ethereum,Polygon"
"""

import os
import sys
import requests
from typing import List, Dict, Any, Optional
import argparse

# Configuration
API_KEY = os.environ.get("MOBULA_API_KEY", "")
BASE_URL = "https://api.mobula.io/api/1"

# Default wallet for demo
DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"

# Supported blockchains (subset of 50+ supported)
SUPPORTED_CHAINS = [
    "Ethereum", "Polygon", "Arbitrum", "Optimism", "Base",
    "BNB Smart Chain", "Avalanche", "Fantom", "zkSync Era", "Linea",
    "Scroll", "Mantle", "Blast", "Mode", "Manta Pacific",
    "Gnosis", "Celo", "Moonbeam", "Moonriver", "Aurora",
    "Cronos", "Harmony", "Metis", "Boba", "Evmos",
    "Kava", "Klaytn", "Velas", "Oasis", "Fuse",
    # Non-EVM
    "Solana", "Bitcoin", "Sui", "Aptos", "TON",
    "Tron", "Near", "Starknet", "Cosmos", "Osmosis"
]


def get_portfolio(
    wallet: str,
    blockchains: Optional[List[str]] = None
) -> dict:
    """
    Fetch portfolio data filtered by specific blockchains.
    
    Args:
        wallet: Ethereum address
        blockchains: List of blockchain names to filter
        
    Returns:
        Portfolio data for specified chains
    """
    params = {"wallet": wallet}
    
    if blockchains:
        params["blockchains"] = ",".join(blockchains)
    
    response = requests.get(
        f"{BASE_URL}/wallet/portfolio",
        params=params,
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def get_transactions(
    wallet: str,
    blockchain: str,
    limit: int = 20
) -> dict:
    """
    Fetch transactions for a specific blockchain.
    
    Args:
        wallet: Ethereum address
        blockchain: Blockchain name
        limit: Number of transactions
        
    Returns:
        Transaction data for the specified chain
    """
    response = requests.get(
        f"{BASE_URL}/wallet/transactions",
        params={
            "wallet": wallet,
            "blockchain": blockchain,
            "limit": limit
        },
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def analyze_chain_distribution(portfolio: dict) -> Dict[str, Dict[str, Any]]:
    """
    Analyze asset distribution across chains.
    
    Args:
        portfolio: Portfolio data from API
        
    Returns:
        Chain-by-chain breakdown with assets and values
    """
    chain_data = {}
    
    assets = portfolio.get("data", {}).get("assets", [])
    
    for asset in assets:
        cross_chain = asset.get("cross_chain_balances", {})
        asset_info = asset.get("asset", {})
        price = asset_info.get("price", 0) or 0
        
        for chain, chain_balance in cross_chain.items():
            if chain not in chain_data:
                chain_data[chain] = {
                    "total_value": 0,
                    "assets": [],
                    "asset_count": 0
                }
            
            balance = chain_balance.get("balance", 0)
            value = balance * price if isinstance(price, (int, float)) else 0
            
            if value > 0.01:  # Skip dust
                chain_data[chain]["total_value"] += value
                chain_data[chain]["assets"].append({
                    "symbol": asset_info.get("symbol", "???"),
                    "name": asset_info.get("name", "Unknown"),
                    "balance": balance,
                    "value": value,
                    "price": price
                })
                chain_data[chain]["asset_count"] += 1
    
    return chain_data


def format_usd(amount: float) -> str:
    """Format a number as USD currency."""
    if amount >= 1_000_000:
        return f"${amount/1_000_000:,.2f}M"
    elif amount >= 1_000:
        return f"${amount:,.2f}"
    elif amount >= 0.01:
        return f"${amount:.2f}"
    else:
        return f"${amount:.6f}"


def display_chain_portfolio(
    wallet: str,
    chains: List[str],
    chain_data: Dict[str, Dict[str, Any]],
    total_balance: float
) -> None:
    """Display chain-specific portfolio analysis."""
    
    print("\n" + "=" * 80)
    print("CHAIN-SPECIFIC PORTFOLIO ANALYSIS")
    print("=" * 80)
    print(f"Wallet: {wallet[:20]}...{wallet[-8:]}")
    print(f"Selected Chains: {', '.join(chains) if chains else 'All'}")
    print(f"Total Portfolio Value: {format_usd(total_balance)}")
    print("=" * 80)
    
    # Sort chains by value
    sorted_chains = sorted(
        chain_data.items(),
        key=lambda x: x[1]["total_value"],
        reverse=True
    )
    
    for chain, data in sorted_chains:
        chain_value = data["total_value"]
        chain_pct = (chain_value / total_balance * 100) if total_balance > 0 else 0
        
        print("\n" + "-" * 80)
        print(f"🔗 {chain.upper()}")
        print(f"   Total Value: {format_usd(chain_value)} ({chain_pct:.1f}% of portfolio)")
        print(f"   Assets: {data['asset_count']}")
        print("-" * 80)
        
        # Sort assets by value
        sorted_assets = sorted(
            data["assets"],
            key=lambda x: x["value"],
            reverse=True
        )
        
        print(f"{'Asset':<15} {'Balance':<18} {'Price':<12} {'Value':<15} {'Chain %'}")
        print("-" * 80)
        
        for asset in sorted_assets[:10]:  # Top 10 per chain
            balance_str = f"{asset['balance']:,.4f}" if asset['balance'] < 1e6 else f"{asset['balance']/1e6:.2f}M"
            asset_pct = (asset['value'] / chain_value * 100) if chain_value > 0 else 0
            
            print(
                f"{asset['symbol']:<15} "
                f"{balance_str:<18} "
                f"{format_usd(asset['price']):<12} "
                f"{format_usd(asset['value']):<15} "
                f"{asset_pct:.1f}%"
            )
        
        if len(sorted_assets) > 10:
            print(f"  ... and {len(sorted_assets) - 10} more assets")


def compare_chains(chain_data: Dict[str, Dict[str, Any]]) -> None:
    """Display chain comparison summary."""
    
    print("\n" + "=" * 80)
    print("CHAIN COMPARISON")
    print("=" * 80)
    
    # Create comparison table
    print(f"{'Chain':<20} {'Value':<15} {'Assets':<10} {'Avg per Asset'}")
    print("-" * 80)
    
    sorted_chains = sorted(
        chain_data.items(),
        key=lambda x: x[1]["total_value"],
        reverse=True
    )
    
    for chain, data in sorted_chains:
        avg_value = data["total_value"] / data["asset_count"] if data["asset_count"] > 0 else 0
        print(
            f"{chain:<20} "
            f"{format_usd(data['total_value']):<15} "
            f"{data['asset_count']:<10} "
            f"{format_usd(avg_value)}"
        )


def list_supported_chains() -> None:
    """Print list of supported blockchains."""
    print("\n" + "=" * 60)
    print("SUPPORTED BLOCKCHAINS (50+)")
    print("=" * 60)
    
    # Group by type
    evm_chains = SUPPORTED_CHAINS[:30]
    non_evm_chains = SUPPORTED_CHAINS[30:]
    
    print("\nEVM Chains:")
    for i, chain in enumerate(evm_chains):
        print(f"  {chain}", end="")
        if (i + 1) % 5 == 0:
            print()
    
    print("\n\nNon-EVM Chains:")
    for chain in non_evm_chains:
        print(f"  {chain}", end="")
    print()


def main():
    """Main function for chain-specific portfolio analysis."""
    
    parser = argparse.ArgumentParser(description="Chain-specific portfolio analysis")
    parser.add_argument("wallet", nargs="?", default=DEFAULT_WALLET, help="Wallet address")
    parser.add_argument("--chains", "-c", type=str, help="Comma-separated list of chains")
    parser.add_argument("--list-chains", "-l", action="store_true", help="List supported chains")
    parser.add_argument("--compare", action="store_true", help="Show chain comparison")
    
    args = parser.parse_args()
    
    if args.list_chains:
        list_supported_chains()
        return
    
    if not API_KEY:
        print("Warning: No API key set. Some features may be limited.")
        print("Set your API key with: export MOBULA_API_KEY='your-key'\n")
    
    # Parse chains
    chains = []
    if args.chains:
        chains = [c.strip() for c in args.chains.split(",")]
        print(f"Filtering by chains: {', '.join(chains)}")
    
    wallet = args.wallet
    
    try:
        # Fetch portfolio (optionally filtered by chains)
        print(f"Fetching portfolio for: {wallet[:20]}...{wallet[-8:]}")
        portfolio = get_portfolio(wallet, chains if chains else None)
        
        total_balance = portfolio.get("data", {}).get("total_wallet_balance", 0)
        
        # Analyze chain distribution
        chain_data = analyze_chain_distribution(portfolio)
        
        # Display results
        display_chain_portfolio(wallet, chains, chain_data, total_balance)
        
        if args.compare:
            compare_chains(chain_data)
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            print("Error: Rate limit exceeded. Please use an API key.")
        elif e.response.status_code == 400:
            print(f"Error: Invalid request - {e.response.text}")
        else:
            print(f"Error: HTTP {e.response.status_code} - {e.response.text}")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"Error: Network error - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
