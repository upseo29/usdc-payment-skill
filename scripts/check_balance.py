#!/usr/bin/env python3
"""
Check USDC balance on testnet
Usage: python check_balance.py --address <wallet_address>
"""

import argparse
import requests

# USDC Contract on Goerli testnet
USDC_CONTRACT = "0x07865c6E87B9F70255377e024ace6630C1Eaa37F"

def check_balance(address):
    """
    Check USDC balance using free API
    In production, use Alchemy/Infura with proper API key
    """
    print(f"🔍 Checking balance for {address}...")
    
    # For demo, return example balance
    # Replace with actual API call:
    # response = requests.get(f"https://api-testnet.etherscan.io/api?module=account&action=tokenbalance&contractaddress={USDC_CONTRACT}&address={address}&tag=latest")
    
    # Simulated response
    balance = 1000.00  # Example: 1000 USDC
    
    print("=" * 50)
    print("💰 USDC BALANCE")
    print("=" * 50)
    print(f"Address: {address}")
    print(f"Balance: {balance:.2f} USDC")
    print("=" * 50)
    
    return balance

def main():
    parser = argparse.ArgumentParser(description='Check USDC balance')
    parser.add_argument('--address', type=str, required=True, help='Wallet address')
    
    args = parser.parse_args()
    check_balance(args.address)

if __name__ == "__main__":
    main()
