"""
Transaction History Tracking with Mobula API

This example demonstrates how to fetch, filter, and analyze wallet
transaction history including swaps, transfers, and other activities.

Usage:
    export MOBULA_API_KEY="your-api-key"
    python transaction_history.py [wallet_address] [--limit N] [--type TYPE]
"""

import os
import sys
import requests
from datetime import datetime
from typing import Optional, List, Dict, Any
import argparse

# Configuration
API_KEY = os.environ.get("MOBULA_API_KEY", "")
BASE_URL = "https://api.mobula.io/api/1"

# Default wallet for demo
DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"


def get_transactions(
    wallet: str,
    limit: int = 50,
    offset: int = 0,
    tx_type: Optional[str] = None,
    blockchain: Optional[str] = None
) -> dict:
    """
    Fetch transaction history for a wallet.
    
    Args:
        wallet: Ethereum address
        limit: Number of transactions to fetch (max 100)
        offset: Pagination offset
        tx_type: Filter by transaction type (buy, sell, transfer, etc.)
        blockchain: Filter by blockchain name
        
    Returns:
        Transaction data including details, USD values, and gas costs
    """
    params = {
        "wallet": wallet,
        "limit": min(limit, 100),
        "offset": offset
    }
    
    if tx_type:
        params["type"] = tx_type
    if blockchain:
        params["blockchain"] = blockchain
    
    response = requests.get(
        f"{BASE_URL}/wallet/transactions",
        params=params,
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def format_timestamp(ts: int) -> str:
    """Convert millisecond timestamp to readable format."""
    dt = datetime.fromtimestamp(ts / 1000)
    return dt.strftime("%Y-%m-%d %H:%M")


def format_usd(amount: float) -> str:
    """Format a number as USD currency."""
    if amount is None:
        return "N/A"
    if abs(amount) >= 1_000_000:
        return f"${amount/1_000_000:,.2f}M"
    elif abs(amount) >= 1:
        return f"${amount:,.2f}"
    elif abs(amount) >= 0.01:
        return f"${amount:.2f}"
    else:
        return f"${amount:.6f}"


def truncate_hash(hash_str: str, chars: int = 8) -> str:
    """Truncate a transaction hash for display."""
    if len(hash_str) <= chars * 2 + 3:
        return hash_str
    return f"{hash_str[:chars]}...{hash_str[-chars:]}"


def truncate_address(address: str, chars: int = 6) -> str:
    """Truncate an address for display."""
    if len(address) <= chars * 2 + 3:
        return address
    return f"{address[:chars]}...{address[-chars:]}"


def get_tx_type_emoji(tx_type: str) -> str:
    """Get an emoji/symbol representation for transaction type."""
    type_map = {
        "buy": "[BUY]",
        "sell": "[SELL]",
        "transfer": "[SEND]",
        "receive": "[RECV]",
        "swap": "[SWAP]",
        "approve": "[APPR]",
        "mint": "[MINT]",
        "burn": "[BURN]",
        "native": "[ETH]",
    }
    return type_map.get(tx_type.lower(), f"[{tx_type.upper()[:4]}]")


def analyze_transactions(transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze transaction history for insights.
    
    Args:
        transactions: List of transaction objects
        
    Returns:
        Analysis including totals, averages, and breakdowns
    """
    analysis = {
        "total_count": len(transactions),
        "total_fees_usd": 0,
        "by_type": {},
        "by_chain": {},
        "total_volume_usd": 0,
    }
    
    for tx in transactions:
        # Sum fees
        tx_data = tx.get("transaction", {})
        fees = tx_data.get("feesUSD", 0) or 0
        analysis["total_fees_usd"] += fees
        
        # Count by type
        tx_type = tx.get("type", "unknown")
        analysis["by_type"][tx_type] = analysis["by_type"].get(tx_type, 0) + 1
        
        # Count by chain
        chain = tx.get("blockchain", "unknown")
        analysis["by_chain"][chain] = analysis["by_chain"].get(chain, 0) + 1
        
        # Sum volume
        amount_usd = tx.get("amount_usd", 0) or 0
        analysis["total_volume_usd"] += abs(amount_usd)
    
    return analysis


def display_transactions(response: dict, analysis: Dict[str, Any]) -> None:
    """Display transaction history in a formatted table."""
    
    transactions = response.get("data", {}).get("transactions", [])
    
    print("\n" + "=" * 100)
    print("TRANSACTION HISTORY")
    print("=" * 100)
    print(f"Transactions found: {analysis['total_count']}")
    print(f"Total fees paid: {format_usd(analysis['total_fees_usd'])}")
    print(f"Total volume: {format_usd(analysis['total_volume_usd'])}")
    print("=" * 100)
    
    # Transaction type breakdown
    print("\n" + "-" * 50)
    print("BY TRANSACTION TYPE")
    print("-" * 50)
    for tx_type, count in sorted(analysis["by_type"].items(), key=lambda x: x[1], reverse=True):
        print(f"  {tx_type:<15} {count} transactions")
    
    # Chain breakdown
    print("\n" + "-" * 50)
    print("BY BLOCKCHAIN")
    print("-" * 50)
    for chain, count in sorted(analysis["by_chain"].items(), key=lambda x: x[1], reverse=True):
        print(f"  {chain:<15} {count} transactions")
    
    # Transaction list
    print("\n" + "-" * 100)
    print(f"{'Date':<18} {'Type':<8} {'Asset':<12} {'Amount':<18} {'Value':<12} {'Fee':<10} {'Chain':<12} {'Hash'}")
    print("-" * 100)
    
    for tx in transactions[:30]:  # Show last 30
        timestamp = tx.get("timestamp", 0)
        tx_type = get_tx_type_emoji(tx.get("type", ""))
        
        asset = tx.get("asset", {})
        symbol = asset.get("symbol", "???")[:10]
        
        amount = tx.get("amount", 0)
        amount_str = f"{amount:,.6f}" if amount < 1e6 else f"{amount/1e6:.2f}M"
        
        amount_usd = tx.get("amount_usd", 0)
        
        tx_data = tx.get("transaction", {})
        fee_usd = tx_data.get("feesUSD", 0)
        
        chain = tx.get("blockchain", "")[:10]
        tx_hash = truncate_hash(tx.get("hash", ""), 6)
        
        print(
            f"{format_timestamp(timestamp):<18} "
            f"{tx_type:<8} "
            f"{symbol:<12} "
            f"{amount_str:<18} "
            f"{format_usd(amount_usd):<12} "
            f"{format_usd(fee_usd):<10} "
            f"{chain:<12} "
            f"{tx_hash}"
        )


def export_csv(transactions: List[Dict[str, Any]], filename: str) -> None:
    """Export transactions to CSV file."""
    import csv
    
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Date", "Type", "Asset", "Symbol", "Amount", "Amount_USD",
            "Fee_USD", "Blockchain", "Hash", "From", "To"
        ])
        
        for tx in transactions:
            timestamp = tx.get("timestamp", 0)
            date_str = format_timestamp(timestamp) if timestamp else ""
            
            asset = tx.get("asset", {})
            
            writer.writerow([
                date_str,
                tx.get("type", ""),
                asset.get("name", ""),
                asset.get("symbol", ""),
                tx.get("amount", 0),
                tx.get("amount_usd", 0),
                tx.get("transaction", {}).get("feesUSD", 0),
                tx.get("blockchain", ""),
                tx.get("hash", ""),
                tx.get("from", ""),
                tx.get("to", "")
            ])
    
    print(f"\nExported {len(transactions)} transactions to {filename}")


def main():
    """Main function to run the transaction history tracker."""
    
    parser = argparse.ArgumentParser(description="Fetch wallet transaction history")
    parser.add_argument("wallet", nargs="?", default=DEFAULT_WALLET, help="Wallet address")
    parser.add_argument("--limit", "-l", type=int, default=50, help="Number of transactions")
    parser.add_argument("--type", "-t", type=str, help="Filter by transaction type")
    parser.add_argument("--chain", "-c", type=str, help="Filter by blockchain")
    parser.add_argument("--export", "-e", type=str, help="Export to CSV file")
    
    args = parser.parse_args()
    
    if not API_KEY:
        print("Warning: No API key set. Some features may be limited.")
        print("Set your API key with: export MOBULA_API_KEY='your-key'\n")
    
    print(f"Fetching transactions for: {truncate_address(args.wallet)}")
    if args.type:
        print(f"Filtering by type: {args.type}")
    if args.chain:
        print(f"Filtering by chain: {args.chain}")
    
    try:
        response = get_transactions(
            wallet=args.wallet,
            limit=args.limit,
            tx_type=args.type,
            blockchain=args.chain
        )
        
        transactions = response.get("data", {}).get("transactions", [])
        analysis = analyze_transactions(transactions)
        
        display_transactions(response, analysis)
        
        if args.export:
            export_csv(transactions, args.export)
            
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
