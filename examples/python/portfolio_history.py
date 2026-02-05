"""
Portfolio History & Performance Tracking with Mobula API

This example demonstrates how to fetch historical portfolio values
and calculate performance metrics over time.

Usage:
    export MOBULA_API_KEY="your-api-key"
    python portfolio_history.py [wallet_address] [--days N]
"""

import os
import sys
import requests
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
import argparse

# Configuration
API_KEY = os.environ.get("MOBULA_API_KEY", "")
BASE_URL = "https://api.mobula.io/api/1"

# Default wallet for demo
DEFAULT_WALLET = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"


def get_portfolio_history(
    wallet: str,
    from_timestamp: Optional[int] = None,
    to_timestamp: Optional[int] = None
) -> dict:
    """
    Fetch historical portfolio value over time.
    
    Args:
        wallet: Ethereum address
        from_timestamp: Start timestamp in milliseconds
        to_timestamp: End timestamp in milliseconds
        
    Returns:
        Historical portfolio data with timestamps and values
    """
    params = {"wallet": wallet}
    
    if from_timestamp:
        params["from"] = from_timestamp
    if to_timestamp:
        params["to"] = to_timestamp
    
    response = requests.get(
        f"{BASE_URL}/wallet/history",
        params=params,
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def get_current_portfolio(wallet: str) -> dict:
    """Fetch current portfolio data."""
    response = requests.get(
        f"{BASE_URL}/wallet/portfolio",
        params={"wallet": wallet},
        headers={"Authorization": API_KEY} if API_KEY else {}
    )
    response.raise_for_status()
    return response.json()


def calculate_performance(
    history: List[Tuple[int, float]],
    current_value: float
) -> dict:
    """
    Calculate performance metrics from historical data.
    
    Args:
        history: List of (timestamp, value) tuples
        current_value: Current portfolio value
        
    Returns:
        Performance metrics including returns, highs, lows
    """
    if not history:
        return {}
    
    values = [v for _, v in history]
    timestamps = [t for t, _ in history]
    
    # Find key metrics
    start_value = values[0] if values else 0
    min_value = min(values) if values else 0
    max_value = max(values) if values else 0
    
    # Calculate returns
    absolute_return = current_value - start_value
    percentage_return = ((current_value / start_value) - 1) * 100 if start_value > 0 else 0
    
    # Find dates of highs/lows
    min_idx = values.index(min_value)
    max_idx = values.index(max_value)
    
    min_date = datetime.fromtimestamp(timestamps[min_idx] / 1000)
    max_date = datetime.fromtimestamp(timestamps[max_idx] / 1000)
    
    # Calculate drawdown from ATH
    drawdown_from_ath = ((current_value / max_value) - 1) * 100 if max_value > 0 else 0
    
    # Calculate average value
    avg_value = sum(values) / len(values) if values else 0
    
    # Calculate volatility (standard deviation)
    if len(values) > 1:
        mean = avg_value
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        volatility = variance ** 0.5
    else:
        volatility = 0
    
    return {
        "start_value": start_value,
        "current_value": current_value,
        "min_value": min_value,
        "max_value": max_value,
        "min_date": min_date,
        "max_date": max_date,
        "absolute_return": absolute_return,
        "percentage_return": percentage_return,
        "drawdown_from_ath": drawdown_from_ath,
        "average_value": avg_value,
        "volatility": volatility,
        "data_points": len(values),
    }


def format_usd(amount: float) -> str:
    """Format a number as USD currency."""
    if amount is None:
        return "N/A"
    if abs(amount) >= 1_000_000_000:
        return f"${amount/1_000_000_000:,.2f}B"
    elif abs(amount) >= 1_000_000:
        return f"${amount/1_000_000:,.2f}M"
    elif abs(amount) >= 1_000:
        return f"${amount:,.2f}"
    else:
        return f"${amount:.2f}"


def draw_ascii_chart(history: List[Tuple[int, float]], width: int = 60, height: int = 15) -> str:
    """
    Create a simple ASCII chart of portfolio value over time.
    
    Args:
        history: List of (timestamp, value) tuples
        width: Chart width in characters
        height: Chart height in lines
        
    Returns:
        ASCII chart string
    """
    if not history or len(history) < 2:
        return "Insufficient data for chart"
    
    values = [v for _, v in history]
    min_val = min(values)
    max_val = max(values)
    val_range = max_val - min_val
    
    if val_range == 0:
        val_range = 1  # Avoid division by zero
    
    # Sample data points to fit width
    step = max(1, len(values) // width)
    sampled = values[::step][:width]
    
    # Create chart
    chart_lines = []
    
    for row in range(height):
        threshold = max_val - (row / (height - 1)) * val_range
        line = ""
        
        for val in sampled:
            if val >= threshold:
                line += "█"
            else:
                line += " "
        
        # Add Y-axis label on certain rows
        if row == 0:
            label = format_usd(max_val)
        elif row == height - 1:
            label = format_usd(min_val)
        elif row == height // 2:
            label = format_usd((max_val + min_val) / 2)
        else:
            label = ""
        
        chart_lines.append(f"{label:>12} │{line}")
    
    # Add X-axis
    chart_lines.append(" " * 13 + "└" + "─" * len(sampled))
    
    # Add time labels
    start_date = datetime.fromtimestamp(history[0][0] / 1000).strftime("%m/%d")
    end_date = datetime.fromtimestamp(history[-1][0] / 1000).strftime("%m/%d")
    x_label = f"{' ' * 13} {start_date}{' ' * (len(sampled) - len(start_date) - len(end_date))}{end_date}"
    chart_lines.append(x_label)
    
    return "\n".join(chart_lines)


def display_performance(
    wallet: str,
    history: List[Tuple[int, float]],
    metrics: dict,
    days: int
) -> None:
    """Display portfolio performance metrics and chart."""
    
    print("\n" + "=" * 80)
    print(f"PORTFOLIO PERFORMANCE ({days}-DAY)")
    print("=" * 80)
    print(f"Wallet: {wallet[:20]}...{wallet[-8:]}")
    print(f"Period: {days} days ({metrics.get('data_points', 0)} data points)")
    print("=" * 80)
    
    # Key metrics
    print("\n" + "-" * 80)
    print("KEY METRICS")
    print("-" * 80)
    
    start_val = metrics.get("start_value", 0)
    current_val = metrics.get("current_value", 0)
    pct_return = metrics.get("percentage_return", 0)
    
    return_color = "\033[92m" if pct_return >= 0 else "\033[91m"
    reset_color = "\033[0m"
    
    print(f"Starting Value:     {format_usd(start_val)}")
    print(f"Current Value:      {format_usd(current_val)}")
    print(f"Absolute Return:    {return_color}{format_usd(metrics.get('absolute_return', 0))}{reset_color}")
    print(f"Percentage Return:  {return_color}{pct_return:+.2f}%{reset_color}")
    
    print("\n" + "-" * 80)
    print("RANGE ANALYSIS")
    print("-" * 80)
    
    max_date = metrics.get("max_date")
    min_date = metrics.get("min_date")
    
    print(f"All-Time High:      {format_usd(metrics.get('max_value', 0))} ({max_date.strftime('%Y-%m-%d') if max_date else 'N/A'})")
    print(f"All-Time Low:       {format_usd(metrics.get('min_value', 0))} ({min_date.strftime('%Y-%m-%d') if min_date else 'N/A'})")
    print(f"Average Value:      {format_usd(metrics.get('average_value', 0))}")
    print(f"Drawdown from ATH:  {metrics.get('drawdown_from_ath', 0):.2f}%")
    print(f"Volatility (σ):     {format_usd(metrics.get('volatility', 0))}")
    
    # ASCII Chart
    print("\n" + "-" * 80)
    print("PORTFOLIO VALUE CHART")
    print("-" * 80)
    print(draw_ascii_chart(history))


def main():
    """Main function to run the portfolio history tracker."""
    
    parser = argparse.ArgumentParser(description="Track portfolio performance over time")
    parser.add_argument("wallet", nargs="?", default=DEFAULT_WALLET, help="Wallet address")
    parser.add_argument("--days", "-d", type=int, default=30, help="Number of days to analyze")
    
    args = parser.parse_args()
    
    if not API_KEY:
        print("Warning: No API key set. Portfolio history requires an API key.")
        print("Set your API key with: export MOBULA_API_KEY='your-key'")
        print("Get a free key at: https://admin.mobula.io\n")
    
    wallet = args.wallet
    days = args.days
    
    # Calculate time range
    now = datetime.now()
    from_date = now - timedelta(days=days)
    from_timestamp = int(from_date.timestamp() * 1000)
    to_timestamp = int(now.timestamp() * 1000)
    
    print(f"Fetching {days}-day history for: {wallet[:20]}...{wallet[-8:]}")
    
    try:
        # Fetch current portfolio
        print("Fetching current portfolio...")
        current = get_current_portfolio(wallet)
        current_value = current.get("data", {}).get("total_wallet_balance", 0)
        
        # Fetch history
        print("Fetching historical data...")
        history_response = get_portfolio_history(wallet, from_timestamp, to_timestamp)
        
        # Extract history data
        history_data = history_response.get("data", {})
        
        # History can be in different formats depending on API version
        if isinstance(history_data, list):
            # Format: [[timestamp, value], ...]
            history = [(item[0], item[1]) for item in history_data if len(item) >= 2]
        elif isinstance(history_data, dict) and "wallet_balance" in history_data:
            # Format: {"wallet_balance": [[timestamp, value], ...]}
            wallet_balance = history_data.get("wallet_balance", [])
            history = [(item[0], item[1]) for item in wallet_balance if len(item) >= 2]
        else:
            history = []
        
        if not history:
            print("\nNo historical data available. This may require an API key.")
            print("Current portfolio value:", format_usd(current_value))
            return
        
        # Calculate performance metrics
        metrics = calculate_performance(history, current_value)
        
        # Display results
        display_performance(wallet, history, metrics, days)
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            print("Error: Rate limit exceeded. Portfolio history requires an API key.")
            print("Get a free key at: https://admin.mobula.io")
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
