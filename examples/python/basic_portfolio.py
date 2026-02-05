"""
Basic Portfolio Tracking with Mobula API

This example demonstrates how to fetch and display a complete portfolio
overview including token balances, prices, and allocations across 50+ chains.

Usage:
    export MOBULA_API_KEY="your-api-key"
    python basic_portfolio.py [wallet_address]
"""

import os
import sys
import requests
from typing import Optional

# Configuration
API_KEY = os.environ.get("MOBULA_API_KEY", "")
BASE_URL = "https://api.mobula.io/api/1"

# Default wallet for demo (Vitalik's wallet)
DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"


def get_portfolio(wallet: str, blockchains: Optional[str] = None) -> dict:
    """
    Fetch portfolio data for a wallet address.
    
    Args:
        wallet: Ethereum address or ENS name
        blockchains: Optional comma-separated list of blockchains to filter
        
    Returns:
        Portfolio data including balances, assets, and allocations
    """
    params = {"wallet": wallet}
    if blockchains:
        params["blockchains"] = blockchains
    
    response = requests.get(
        f"{BASE_URL}/wallet/portfolio",
        params=params,
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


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


def format_token_balance(balance: float, symbol: str) -> str:
    """Format token balance with appropriate precision."""
    if balance >= 1_000_000:
        return f"{balance/1_000_000:,.2f}M {symbol}"
    elif balance >= 1:
        return f"{balance:,.4f} {symbol}"
    else:
        return f"{balance:.8f} {symbol}"


def display_portfolio(portfolio: dict) -> None:
    """Display portfolio data in a formatted table."""
    data = portfolio.get("data", {})
    total_balance = data.get("total_wallet_balance", 0)
    assets = data.get("assets", [])
    wallets = data.get("wallets", [])
    
    print("\n" + "=" * 70)
    print("PORTFOLIO SUMMARY")
    print("=" * 70)
    print(f"Wallets: {', '.join(wallets[:3])}{'...' if len(wallets) > 3 else ''}")
    print(f"Total Value: {format_usd(total_balance)}")
    print(f"Total Assets: {len(assets)}")
    print("=" * 70)
    
    # Sort assets by estimated balance (value)
    sorted_assets = sorted(
        assets,
        key=lambda x: x.get("estimated_balance", 0),
        reverse=True
    )
    
    # Display top holdings
    print("\n" + "-" * 70)
    print(f"{'Asset':<20} {'Balance':<20} {'Value':<15} {'24h %':<10} {'Allocation'}")
    print("-" * 70)
    
    for asset in sorted_assets[:15]:  # Show top 15 assets
        asset_info = asset.get("asset", {})
        name = asset_info.get("symbol", "Unknown")[:18]
        balance = asset.get("token_balance", 0)
        value = asset.get("estimated_balance", 0)
        change_24h = asset.get("price_change_24h", 0)
        allocation = asset.get("allocation", 0)
        
        # Skip dust amounts (less than $0.01)
        if value < 0.01:
            continue
            
        change_str = f"{change_24h:+.2f}%" if change_24h else "N/A"
        change_color = "\033[92m" if change_24h > 0 else "\033[91m" if change_24h < 0 else ""
        reset_color = "\033[0m" if change_24h else ""
        
        print(
            f"{name:<20} "
            f"{format_token_balance(balance, ''):<20} "
            f"{format_usd(value):<15} "
            f"{change_color}{change_str:<10}{reset_color} "
            f"{allocation:.2f}%"
        )
    
    # Show chain distribution
    print("\n" + "-" * 70)
    print("CHAIN DISTRIBUTION")
    print("-" * 70)
    
    chain_totals = {}
    for asset in assets:
        cross_chain = asset.get("cross_chain_balances", {})
        for chain, chain_data in cross_chain.items():
            balance = chain_data.get("balance", 0)
            # Get asset price to calculate USD value
            asset_price = asset.get("asset", {}).get("price", 0) or 0
            if isinstance(asset_price, (int, float)):
                usd_value = balance * asset_price
            else:
                usd_value = 0
            chain_totals[chain] = chain_totals.get(chain, 0) + usd_value
    
    # Sort chains by total value
    sorted_chains = sorted(chain_totals.items(), key=lambda x: x[1], reverse=True)
    
    for chain, value in sorted_chains[:10]:
        if value >= 0.01:
            percentage = (value / total_balance * 100) if total_balance > 0 else 0
            print(f"{chain:<20} {format_usd(value):<15} ({percentage:.1f}%)")


def main():
    """Main function to run the portfolio tracker."""
    wallet = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WALLET
    
    if not API_KEY:
        print("Warning: No API key set. Some features may be limited.")
        print("Set your API key with: export MOBULA_API_KEY='your-key'")
        print("Get a free key at: https://admin.mobula.io\n")
    
    print(f"Fetching portfolio for: {wallet}")
    
    try:
        portfolio = get_portfolio(wallet)
        display_portfolio(portfolio)
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            print("Error: Rate limit exceeded. Please wait or use an API key.")
        elif e.response.status_code == 400:
            print(f"Error: Invalid wallet address: {wallet}")
        elif e.response.status_code == 401:
            print("Error: Invalid API key. Check your credentials.")
        else:
            print(f"Error: HTTP {e.response.status_code} - {e.response.text}")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"Error: Network error - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
