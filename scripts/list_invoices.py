#!/usr/bin/env python3
"""
List all invoices
Usage: python list_invoices.py --status pending|paid|all
"""

import argparse
import json
import os
from datetime import datetime

INVOICE_DB = os.path.expanduser("~/.usdc_invoices.json")

def load_invoices():
    if os.path.exists(INVOICE_DB):
        with open(INVOICE_DB, 'r') as f:
            return json.load(f)
    return {}

def list_invoices(status_filter='all'):
    invoices = load_invoices()
    
    if not invoices:
        print("No invoices found.")
        return
    
    filtered = {}
    for inv_id, inv in invoices.items():
        if status_filter == 'all' or inv['status'] == status_filter:
            filtered[inv_id] = inv
    
    print("=" * 70)
    print(f"📋 INVOICE LIST (Status: {status_filter.upper()})")
    print("=" * 70)
    
    total_pending = 0
    total_paid = 0
    
    for inv_id, inv in filtered.items():
        status_icon = "✅" if inv['status'] == 'paid' else "⏳"
        print(f"\n{status_icon} Invoice: {inv_id}")
        print(f"   Amount: {inv['amount']} {inv['currency']}")
        print(f"   Description: {inv['description']}")
        print(f"   Status: {inv['status']}")
        print(f"   Created: {inv['created_at'][:10]}")
        print(f"   Due: {inv['due_date'][:10]}")
        
        if inv['status'] == 'paid':
            total_paid += inv['amount']
            print(f"   Paid at: {inv['paid_at'][:10] if inv['paid_at'] else 'N/A'}")
        else:
            total_pending += inv['amount']
    
    print("\n" + "=" * 70)
    print(f"💰 Total Pending: {total_pending:.2f} USDC")
    print(f"💰 Total Paid: {total_paid:.2f} USDC")
    print("=" * 70)

def main():
    parser = argparse.ArgumentParser(description='List invoices')
    parser.add_argument('--status', type=str, default='all', 
                       choices=['all', 'pending', 'paid'],
                       help='Filter by status')
    
    args = parser.parse_args()
    list_invoices(args.status)

if __name__ == "__main__":
    main()
