#!/usr/bin/env python3
"""
Check USDC balance for an Ethereum address
Usage:
    python check_balance.py --address <wallet_address>
    python check_balance.py --address <wallet_address> --detailed
"""

import argparse
import os
import json
from decimal import Decimal

# Try to import web3
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False
    print("⚠️  web3.py not installed. Running in demo mode.")

# USDC Contract on Sepolia Testnet
USDC_CONTRACT = "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238"
USDC_DECIMALS = 6

# ERC20 ABI (minimal for balanceOf)
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    }
]

# Alchemy RPC endpoint
ALCHEMY_URL = "https://eth-sepolia.g.alchemy.com/v2/"


def get_web3_connection():
    """Get Web3 connection"""
    api_key = os.getenv("ALCHEMY_API_KEY")
    if not api_key:
        print("⚠️  ALCHEMY_API_KEY not set. Using mock mode.")
        return None
    
    try:
        w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL + api_key))
        if w3.is_connected():
            return w3
        else:
            print("⚠️  Could not connect to Ethereum. Using mock mode.")
            return None
    except Exception as e:
        print(f"⚠️  Web3 error: {e}. Using mock mode.")
        return None


def check_eth_balance(w3, address):
    """Check ETH balance"""
    if not w3 or not WEB3_AVAILABLE:
        return {
            "balance": 1.5,
            "symbol": "ETH",
            "usd_value": 3000.00
        }
    
    try:
        balance_wei = w3.eth.get_balance(address)
        balance_eth = w3.from_wei(balance_wei, "ether")
        
        return {
            "balance": float(balance_eth),
            "symbol": "ETH",
            "usd_value": None  # Would need price API
        }
    except Exception as e:
        print(f"Error checking ETH balance: {e}")
        return None


def check_usdc_balance(w3, address):
    """Check USDC balance"""
    if not w3 or not WEB3_AVAILABLE:
        # Mock mode
        return {
            "balance": 1000.00,
            "symbol": "USDC",
            "contract": USDC_CONTRACT,
            "decimals": USDC_DECIMALS
        }
    
    try:
        # Create contract instance
        contract = w3.eth.contract(address=USDC_CONTRACT, abi=ERC20_ABI)
        
        # Get balance
        balance_raw = contract.functions.balanceOf(address).call()
        decimals = contract.functions.decimals().call()
        symbol = contract.functions.symbol().call()
        
        balance = balance_raw / (10 ** decimals)
        
        return {
            "balance": balance,
            "symbol": symbol,
            "contract": USDC_CONTRACT,
            "decimals": decimals,
            "raw_balance": balance_raw
        }
    except Exception as e:
        print(f"Error checking USDC balance: {e}")
        return None


def check_all_tokens(w3, address):
    """Check multiple token balances"""
    tokens = {
        "ETH": lambda: check_eth_balance(w3, address),
        "USDC": lambda: check_usdc_balance(w3, address)
    }
    
    results = {}
    for token_name, check_fn in tokens.items():
        result = check_fn()
        if result:
            results[token_name] = result
    
    return results


def format_balance(balance_info):
    """Format balance for display"""
    symbol = balance_info["symbol"]
    balance = balance_info["balance"]
    
    if balance >= 1:
        return f"{balance:,.4f} {symbol}"
    else:
        return f"{balance:.6f} {symbol}"


def main():
    parser = argparse.ArgumentParser(description="USDC Balance Checker")
    parser.add_argument("--address", type=str, required=True, help="Ethereum wallet address")
    parser.add_argument("--detailed", action="store_true", help="Show detailed info")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--token", type=str, choices=["ETH", "USDC", "all"], 
                        default="all", help="Token to check")
    
    args = parser.parse_args()
    
    address = args.address
    if not address.startswith("0x"):
        address = "0x" + address
    
    # Validate address
    if WEB3_AVAILABLE:
        if not Web3.is_address(address):
            print(f"❌ Invalid Ethereum address: {address}")
            return
        address = Web3.to_checksum_address(address)
    
    print(f"\n💳 Checking balance for: {address}\n")
    
    w3 = get_web3_connection()
    
    if args.token == "all":
        balances = check_all_tokens(w3, address)
    elif args.token == "ETH":
        balances = {"ETH": check_eth_balance(w3, address)}
    elif args.token == "USDC":
        balances = {"USDC": check_usdc_balance(w3, address)}
    
    if args.json:
        print(json.dumps(balances, indent=2))
    else:
        print("=" * 50)
        for token, info in balances.items():
            if info:
                print(f"\n🪙 {token}:")
                print(f"   Balance: {format_balance(info)}")
                if args.detailed:
                    if "contract" in info:
                        print(f"   Contract: {info['contract']}")
                    if "decimals" in info:
                        print(f"   Decimals: {info['decimals']}")
                    if info.get("usd_value"):
                        print(f"   USD Value: ${info['usd_value']:,.2f}")
        print("\n" + "=" * 50)
        
        # Sepolia info
        print("\nℹ️  Network: Ethereum Sepolia Testnet")
        print("   Explorer: https://sepolia.etherscan.io/address/" + address)


if __name__ == "__main__":
    main()
