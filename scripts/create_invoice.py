#!/usr/bin/env python3
"""
Create and manage USDC invoices
Usage:
    python create_invoice.py --amount 100 --description "Consulting fee" --due 7
    python create_invoice.py --list
    python create_invoice.py --list --status pending
    python create_invoice.py --get <invoice_id>
"""

import json
import uuid
import argparse
import os
from datetime import datetime, timedelta
from pathlib import Path

# USDC Contract on Sepolia Testnet
USDC_CONTRACT = "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238"

# Data storage path
DATA_DIR = Path(__file__).parent.parent / "assets" / "data"
INVOICES_FILE = DATA_DIR / "invoices.json"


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


def generate_payment_address(invoice_id):
    """Generate a unique payment address for an invoice
    
    In production, this would derive an address from a master key.
    For hackathon/demo, we generate a deterministic placeholder.
    """
    # Create a deterministic ethereum-style address from invoice_id
    import hashlib
    hash_obj = hashlib.sha256(invoice_id.encode())
    address = "0x" + hash_obj.hexdigest()[:40]
    return address


def create_invoice(amount, description, due_days=7, client_email=None, client_name=None):
    """Create a new USDC invoice"""
    invoice_id = str(uuid.uuid4())[:8]  # Shortened for readability
    
    now = datetime.now()
    due_date = now + timedelta(days=due_days)
    
    invoice = {
        "id": invoice_id,
        "amount": float(amount),
        "currency": "USDC",
        "description": description,
        "client_name": client_name,
        "client_email": client_email,
        "created_at": now.isoformat(),
        "due_date": due_date.isoformat(),
        "status": "pending",
        "payment_address": generate_payment_address(invoice_id),
        "tx_hash": None,
        "paid_at": None,
        "notes": ""
    }
    
    data = load_invoices()
    data["invoices"].append(invoice)
    save_invoices(data)
    
    return invoice


def list_invoices(status=None):
    """List all invoices, optionally filtered by status"""
    data = load_invoices()
    invoices = data["invoices"]
    
    if status:
        invoices = [inv for inv in invoices if inv["status"] == status]
    
    return invoices


def get_invoice(invoice_id):
    """Get a specific invoice by ID"""
    data = load_invoices()
    for inv in data["invoices"]:
        if inv["id"] == invoice_id:
            return inv
    return None


def update_invoice(invoice_id, updates):
    """Update invoice fields"""
    data = load_invoices()
    for i, inv in enumerate(data["invoices"]):
        if inv["id"] == invoice_id:
            data["invoices"][i].update(updates)
            save_invoices(data)
            return data["invoices"][i]
    return None


def format_invoice(invoice):
    """Format invoice for display"""
    lines = [
        f"📄 Invoice: {invoice['id']}",
        f"   Amount: {invoice['amount']} {invoice['currency']}",
        f"   Description: {invoice['description']}",
        f"   Status: {invoice['status'].upper()}",
        f"   Created: {invoice['created_at'][:10]}",
        f"   Due Date: {invoice['due_date'][:10]}",
        f"   Payment Address: {invoice['payment_address']}",
    ]
    if invoice.get('client_name'):
        lines.append(f"   Client: {invoice['client_name']}")
    if invoice.get('tx_hash'):
        lines.append(f"   Transaction: {invoice['tx_hash']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="USDC Invoice Manager")
    parser.add_argument("--amount", type=float, help="Invoice amount in USDC")
    parser.add_argument("--description", type=str, help="Invoice description")
    parser.add_argument("--due", type=int, default=7, help="Due date in days (default: 7)")
    parser.add_argument("--client-name", type=str, help="Client name")
    parser.add_argument("--client-email", type=str, help="Client email")
    parser.add_argument("--list", action="store_true", help="List all invoices")
    parser.add_argument("--status", type=str, choices=["pending", "paid", "overdue", "cancelled"], 
                        help="Filter by status")
    parser.add_argument("--get", type=str, help="Get specific invoice by ID")
    parser.add_argument("--cancel", type=str, help="Cancel an invoice by ID")
    parser.add_argument("--export", type=str, choices=["json", "csv"], help="Export invoices")
    parser.add_argument("--output", type=str, help="Output file for export")
    
    args = parser.parse_args()
    
    if args.list:
        invoices = list_invoices(args.status)
        if not invoices:
            print("No invoices found.")
            return
        
        status_filter = f" ({args.status})" if args.status else ""
        print(f"\n📋 Invoices{status_filter}:\n")
        print("-" * 60)
        for inv in invoices:
            print(format_invoice(inv))
            print("-" * 60)
        print(f"\nTotal: {len(invoices)} invoices")
        
    elif args.get:
        invoice = get_invoice(args.get)
        if invoice:
            print("\n" + format_invoice(invoice))
        else:
            print(f"❌ Invoice {args.get} not found")
            
    elif args.cancel:
        invoice = update_invoice(args.cancel, {"status": "cancelled"})
        if invoice:
            print(f"✅ Invoice {args.cancel} cancelled")
        else:
            print(f"❌ Invoice {args.cancel} not found")
            
    elif args.export:
        invoices = list_invoices(args.status)
        output_file = args.output or f"invoices_{datetime.now().strftime('%Y%m%d')}.{args.export}"
        
        if args.export == "json":
            with open(output_file, 'w') as f:
                json.dump(invoices, f, indent=2)
        else:  # csv
            import csv
            if invoices:
                with open(output_file, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=invoices[0].keys())
                    writer.writeheader()
                    writer.writerows(invoices)
        
        print(f"✅ Exported {len(invoices)} invoices to {output_file}")
        
    elif args.amount and args.description:
        invoice = create_invoice(
            amount=args.amount,
            description=args.description,
            due_days=args.due,
            client_name=args.client_name,
            client_email=args.client_email
        )
        print("\n✅ Invoice Created Successfully!\n")
        print(format_invoice(invoice))
        print("\n🔗 Share this payment address with your client:")
        print(f"   {invoice['payment_address']}")
        print(f"\n💡 To verify payment later:")
        print(f"   python scripts/verify_payment.py --invoice-id {invoice['id']} --tx-hash <TRANSACTION_HASH>")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
