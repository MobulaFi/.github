"""
Multi-Wallet Portfolio Aggregation with Mobula API

This example shows how to aggregate multiple wallets into a unified
portfolio view, useful for tracking holdings across different addresses.

Usage:
    export MOBULA_API_KEY="your-api-key"
    python multi_wallet.py wallet1,wallet2,wallet3
"""

import os
import sys
import requests
from typing import List, Dict, Any
from collections import defaultdict

# Configuration
API_KEY = os.environ.get("MOBULA_API_KEY", "")
BASE_URL = "https://api.mobula.io/api/1"

# Example wallets for demo
DEFAULT_WALLETS = [
    "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",  # Vitalik
    "0x220866B1A2219f40e72f5c628B65D54268cA3A9D",  # Example wallet
]


def get_multi_wallet_portfolio(wallets: List[str]) -> dict:
    """
    Fetch aggregated portfolio data for multiple wallet addresses.
    
    The Mobula API supports passing multiple wallets comma-separated,
    which returns a unified portfolio view.
    
    Args:
        wallets: List of Ethereum addresses
        
    Returns:
        Aggregated portfolio data
    """
    wallet_param = ",".join(wallets)
    
    response = requests.get(
        f"{BASE_URL}/wallet/portfolio",
        params={"wallet": wallet_param},
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def get_individual_portfolios(wallets: List[str]) -> Dict[str, dict]:
    """
    Fetch individual portfolio data for each wallet.
    
    Useful when you need per-wallet breakdown.
    
    Args:
        wallets: List of Ethereum addresses
        
    Returns:
        Dictionary mapping wallet addresses to their portfolio data
    """
    portfolios = {}
    
    for wallet in wallets:
        try:
            response = requests.get(
                f"{BASE_URL}/wallet/portfolio",
                params={"wallet": wallet},
                headers={"Authorization": API_KEY} if API_KEY else {}
            )
            response.raise_for_status()
            portfolios[wallet] = response.json()
        except requests.exceptions.RequestException as e:
            print(f"Warning: Failed to fetch portfolio for {wallet}: {e}")
            portfolios[wallet] = None
    
    return portfolios


def calculate_wallet_breakdown(portfolios: Dict[str, dict]) -> Dict[str, float]:
    """
    Calculate total value per wallet from individual portfolios.
    
    Args:
        portfolios: Dictionary of wallet -> portfolio data
        
    Returns:
        Dictionary mapping wallet addresses to their total USD value
    """
    breakdown = {}
    
    for wallet, portfolio in portfolios.items():
        if portfolio and "data" in portfolio:
            breakdown[wallet] = portfolio["data"].get("total_wallet_balance", 0)
        else:
            breakdown[wallet] = 0
    
    return breakdown


def aggregate_by_asset(portfolios: Dict[str, dict]) -> Dict[str, Dict[str, Any]]:
    """
    Aggregate holdings by asset across all wallets.
    
    Args:
        portfolios: Dictionary of wallet -> portfolio data
        
    Returns:
        Dictionary mapping asset symbols to aggregated data
    """
    aggregated = defaultdict(lambda: {
        "total_balance": 0,
        "total_value": 0,
        "wallets": [],
        "asset_info": None
    })
    
    for wallet, portfolio in portfolios.items():
        if not portfolio or "data" not in portfolio:
            continue
            
        for asset in portfolio["data"].get("assets", []):
            symbol = asset.get("asset", {}).get("symbol", "Unknown")
            
            aggregated[symbol]["total_balance"] += asset.get("token_balance", 0)
            aggregated[symbol]["total_value"] += asset.get("estimated_balance", 0)
            aggregated[symbol]["wallets"].append(wallet)
            
            if not aggregated[symbol]["asset_info"]:
                aggregated[symbol]["asset_info"] = asset.get("asset", {})
    
    return dict(aggregated)


def format_usd(amount: float) -> str:
    """Format a number as USD currency."""
    if amount >= 1_000_000:
        return f"${amount/1_000_000:,.2f}M"
    elif amount >= 1_000:
        return f"${amount:,.2f}"
    else:
        return f"${amount:.2f}"


def truncate_address(address: str, chars: int = 6) -> str:
    """Truncate an address for display."""
    if len(address) <= chars * 2 + 3:
        return address
    return f"{address[:chars]}...{address[-chars:]}"


def display_multi_wallet_portfolio(
    aggregated_portfolio: dict,
    individual_portfolios: Dict[str, dict]
) -> None:
    """Display the multi-wallet portfolio summary."""
    
    data = aggregated_portfolio.get("data", {})
    total_balance = data.get("total_wallet_balance", 0)
    wallets = data.get("wallets", [])
    
    print("\n" + "=" * 80)
    print("MULTI-WALLET PORTFOLIO SUMMARY")
    print("=" * 80)
    print(f"Total Wallets: {len(wallets)}")
    print(f"Total Portfolio Value: {format_usd(total_balance)}")
    print("=" * 80)
    
    # Per-wallet breakdown
    print("\n" + "-" * 80)
    print("WALLET BREAKDOWN")
    print("-" * 80)
    print(f"{'Wallet':<45} {'Value':<15} {'Share'}")
    print("-" * 80)
    
    wallet_values = calculate_wallet_breakdown(individual_portfolios)
    sorted_wallets = sorted(wallet_values.items(), key=lambda x: x[1], reverse=True)
    
    for wallet, value in sorted_wallets:
        share = (value / total_balance * 100) if total_balance > 0 else 0
        print(f"{truncate_address(wallet, 18):<45} {format_usd(value):<15} {share:.1f}%")
    
    # Asset aggregation
    print("\n" + "-" * 80)
    print("AGGREGATED HOLDINGS (by asset)")
    print("-" * 80)
    print(f"{'Asset':<15} {'Total Balance':<20} {'Total Value':<15} {'Wallets'}")
    print("-" * 80)
    
    asset_aggregation = aggregate_by_asset(individual_portfolios)
    sorted_assets = sorted(
        asset_aggregation.items(),
        key=lambda x: x[1]["total_value"],
        reverse=True
    )
    
    for symbol, data in sorted_assets[:15]:
        if data["total_value"] < 0.01:
            continue
            
        balance_str = f"{data['total_balance']:,.4f}" if data['total_balance'] < 1e6 else f"{data['total_balance']/1e6:.2f}M"
        wallet_count = len(set(data["wallets"]))
        
        print(
            f"{symbol:<15} "
            f"{balance_str:<20} "
            f"{format_usd(data['total_value']):<15} "
            f"{wallet_count}"
        )
    
    # Chain distribution across all wallets
    print("\n" + "-" * 80)
    print("CHAIN DISTRIBUTION (all wallets)")
    print("-" * 80)
    
    chain_totals = defaultdict(float)
    for asset in data.get("assets", []):
        cross_chain = asset.get("cross_chain_balances", {})
        price = asset.get("asset", {}).get("price", 0) or 0
        
        for chain, chain_data in cross_chain.items():
            balance = chain_data.get("balance", 0)
            if isinstance(price, (int, float)):
                chain_totals[chain] += balance * price
    
    sorted_chains = sorted(chain_totals.items(), key=lambda x: x[1], reverse=True)
    
    for chain, value in sorted_chains[:10]:
        if value >= 0.01:
            percentage = (value / total_balance * 100) if total_balance > 0 else 0
            print(f"{chain:<20} {format_usd(value):<15} ({percentage:.1f}%)")


def main():
    """Main function to run the multi-wallet portfolio tracker."""
    
    # Parse wallets from command line or use defaults
    if len(sys.argv) > 1:
        wallets = sys.argv[1].split(",")
    else:
        wallets = DEFAULT_WALLETS
    
    if not API_KEY:
        print("Warning: No API key set. Some features may be limited.")
        print("Set your API key with: export MOBULA_API_KEY='your-key'\n")
    
    print(f"Tracking {len(wallets)} wallet(s):")
    for wallet in wallets:
        print(f"  - {truncate_address(wallet)}")
    
    try:
        # Fetch aggregated portfolio
        print("\nFetching aggregated portfolio...")
        aggregated = get_multi_wallet_portfolio(wallets)
        
        # Fetch individual portfolios for breakdown
        print("Fetching individual wallet data...")
        individual = get_individual_portfolios(wallets)
        
        display_multi_wallet_portfolio(aggregated, individual)
        
    except requests.exceptions.HTTPError as e:
        print(f"Error: HTTP {e.response.status_code} - {e.response.text}")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"Error: Network error - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
