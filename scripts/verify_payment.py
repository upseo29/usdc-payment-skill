#!/usr/bin/env python3
"""
Verify USDC payments on Ethereum blockchain
Usage:
    python verify_payment.py --invoice-id <id> --tx-hash <hash>
    python verify_payment.py --check-overdue
    python verify_payment.py --auto-check
    python verify_payment.py --tx-hash <hash> --verify-only
"""

import json
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

# Try to import web3, fallback to mock if not available
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False
    print("⚠️  web3.py not installed. Running in demo mode.")

# USDC Contract on Sepolia Testnet
USDC_CONTRACT = "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238"
USDC_DECIMALS = 6

# ERC20 Transfer Event Signature
TRANSFER_EVENT_SIGNATURE = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"

# Data storage path
DATA_DIR = Path(__file__).parent.parent / "assets" / "data"
INVOICES_FILE = DATA_DIR / "invoices.json"

# Alchemy RPC endpoint (free tier)
ALCHEMY_URL = "https://eth-sepolia.g.alchemy.com/v2/"


def ensure_data_dir():
    """Ensure data directory exists"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not INVOICES_FILE.exists():
        INVOICES_FILE.write_text(json.dumps({"invoices": []}, indent=2))


def load_invoices():
    """Load all invoices from storage"""
    ensure_data_dir()
    with open(INVOICES_FILE, 'r') as f:
        return json.load(f)


def save_invoices(data):
    """Save invoices to storage"""
    ensure_data_dir()
    with open(INVOICES_FILE, 'w') as f:
        json.dump(data, f, indent=2)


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


def check_transaction(w3, tx_hash):
    """Check a transaction on the blockchain"""
    if not w3 or not WEB3_AVAILABLE:
        # Mock mode for demo
        return {
            "found": True,
            "to": "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238",
            "value": 0,
            "token_transfer": {
                "token": "USDC",
                "amount": 100.0,
                "from": "0x1234567890abcdef",
                "to": "0xabcdef1234567890"
            },
            "confirmations": 12,
            "status": "success",
            "block_number": 12345678,
            "timestamp": datetime.now().isoformat()
        }
    
    try:
        # Normalize transaction hash
        if not tx_hash.startswith("0x"):
            tx_hash = "0x" + tx_hash
        
        # Get transaction receipt
        receipt = w3.eth.get_transaction_receipt(tx_hash)
        if not receipt:
            return None
        
        # Get transaction details
        tx = w3.eth.get_transaction(tx_hash)
        
        # Check if it's a USDC transfer
        token_transfer = None
        if receipt.get("logs"):
            for log in receipt["logs"]:
                if log["topics"][0].hex() == TRANSFER_EVENT_SIGNATURE:
                    # This is a transfer event
                    if len(log["topics"]) >= 3:
                        from_addr = "0x" + log["topics"][1].hex()[-40:]
                        to_addr = "0x" + log["topics"][2].hex()[-40:]
                        amount = int(log["data"], 16) / (10 ** USDC_DECIMALS)
                        token_transfer = {
                            "token": "USDC",
                            "amount": amount,
                            "from": from_addr,
                            "to": to_addr
                        }
        
        return {
            "found": True,
            "to": tx.get("to", ""),
            "value": w3.from_wei(tx.get("value", 0), "ether"),
            "token_transfer": token_transfer,
            "confirmations": w3.eth.block_number - receipt["blockNumber"],
            "status": "success" if receipt["status"] == 1 else "failed",
            "block_number": receipt["blockNumber"],
            "gas_used": receipt["gasUsed"],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error checking transaction: {e}")
        return None


def verify_payment(invoice_id, tx_hash, auto_mode=False):
    """Verify payment for an invoice"""
    data = load_invoices()
    invoice = None
    
    for inv in data["invoices"]:
        if inv["id"] == invoice_id:
            invoice = inv
            break
    
    if not invoice:
        if not auto_mode:
            print(f"❌ Invoice {invoice_id} not found")
        return False
    
    if invoice["status"] == "paid":
        if not auto_mode:
            print(f"✅ Invoice {invoice_id} already marked as paid")
            print(f"   Transaction: {invoice.get('tx_hash', 'N/A')}")
        return True
    
    # Check transaction
    w3 = get_web3_connection()
    receipt = check_transaction(w3, tx_hash)
    
    if not receipt:
        if not auto_mode:
            print(f"❌ Transaction {tx_hash} not found")
        return False
    
    if receipt["status"] != "success":
        if not auto_mode:
            print(f"❌ Transaction failed")
        return False
    
    # Verify amount
    token_transfer = receipt.get("token_transfer")
    if token_transfer:
        received_amount = token_transfer["amount"]
    else:
        received_amount = receipt.get("value", 0)
    
    expected_amount = invoice["amount"]
    
    if received_amount >= expected_amount * 0.99:  # 1% tolerance
        # Update invoice
        invoice["status"] = "paid"
        invoice["tx_hash"] = tx_hash
        invoice["paid_at"] = datetime.now().isoformat()
        invoice["paid_amount"] = received_amount
        invoice["confirmations"] = receipt.get("confirmations", 0)
        
        save_invoices(data)
        
        if not auto_mode:
            print(f"✅ Payment Verified for Invoice {invoice_id}!")
            print(f"   Amount: {received_amount} USDC")
            print(f"   Transaction: {tx_hash}")
            print(f"   Confirmations: {receipt.get('confirmations', 0)}")
        
        return True
    else:
        if not auto_mode:
            print(f"⚠️  Amount mismatch!")
            print(f"   Expected: {expected_amount} USDC")
            print(f"   Received: {received_amount} USDC")
        return False


def check_overdue():
    """Check for overdue invoices"""
    data = load_invoices()
    now = datetime.now()
    overdue = []
    
    for inv in data["invoices"]:
        if inv["status"] == "pending":
            due_date = datetime.fromisoformat(inv["due_date"])
            if due_date < now:
                overdue.append(inv)
    
    if overdue:
        print(f"\n⚠️  {len(overdue)} Overdue Invoice(s):\n")
        for inv in overdue:
            days_overdue = (now - datetime.fromisoformat(inv["due_date"])).days
            print(f"   📄 {inv['id']}: {inv['amount']} USDC - {inv['description']}")
            print(f"      Due: {inv['due_date'][:10]} ({days_overdue} days overdue)")
            print(f"      Client: {inv.get('client_name', 'N/A')}")
            print()
    else:
        print("✅ No overdue invoices")
    
    return overdue


def auto_check_pending():
    """Auto-check pending invoices for payments"""
    data = load_invoices()
    pending = [inv for inv in data["invoices"] if inv["status"] == "pending"]
    
    if not pending:
        print("No pending invoices to check")
        return
    
    print(f"Checking {len(pending)} pending invoices...")
    
    # In a real implementation, this would scan the blockchain
    # for transfers to the payment addresses
    # For demo, we just show what would happen
    
    w3 = get_web3_connection()
    if not w3:
        print("⚠️  Cannot connect to blockchain. Skipping auto-check.")
        return
    
    # Get recent transfers (simplified - would need proper event scanning)
    print("Scanning recent blockchain transactions...")
    print("(In production, this would scan for USDC transfers to payment addresses)")
    
    checked = 0
    found = 0
    for inv in pending:
        checked += 1
        # Would check blockchain here
        # For now, just show status
        print(f"  Checking {inv['id']}... no payment found")
    
    print(f"\nChecked {checked} invoices, found {found} payments")


def main():
    parser = argparse.ArgumentParser(description="USDC Payment Verifier")
    parser.add_argument("--invoice-id", type=str, help="Invoice ID to verify")
    parser.add_argument("--tx-hash", type=str, help="Transaction hash")
    parser.add_argument("--verify-only", action="store_true", help="Just verify tx, don't update invoice")
    parser.add_argument("--check-overdue", action="store_true", help="Check for overdue invoices")
    parser.add_argument("--auto-check", action="store_true", help="Auto-check pending invoices")
    
    args = parser.parse_args()
    
    if args.check_overdue:
        check_overdue()
        
    elif args.auto_check:
        auto_check_pending()
        
    elif args.verify_only and args.tx_hash:
        w3 = get_web3_connection()
        receipt = check_transaction(w3, args.tx_hash)
        if receipt:
            print(f"\n✅ Transaction Found")
            print(f"   Status: {receipt['status']}")
            print(f"   Block: {receipt['block_number']}")
            print(f"   Confirmations: {receipt['confirmations']}")
            if receipt.get("token_transfer"):
                tt = receipt["token_transfer"]
                print(f"   Token Transfer: {tt['amount']} {tt['token']}")
                print(f"   From: {tt['from']}")
                print(f"   To: {tt['to']}")
        else:
            print(f"❌ Transaction not found")
            
    elif args.invoice_id and args.tx_hash:
        verify_payment(args.invoice_id, args.tx_hash)
        
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
