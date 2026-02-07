#!/usr/bin/env python3
"""
Generate financial reports from invoices
Usage:
    python generate_report.py --type summary
    python generate_report.py --type revenue --start-date 2024-01-01 --end-date 2024-12-31
    python generate_report.py --type outstanding
    python generate_report.py --export csv
"""

import json
import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# Data storage path
DATA_DIR = Path(__file__).parent.parent / "assets" / "data"
INVOICES_FILE = DATA_DIR / "invoices.json"


def load_invoices():
    """Load all invoices from storage"""
    if not INVOICES_FILE.exists():
        return {"invoices": []}
    with open(INVOICES_FILE, 'r') as f:
        return json.load(f)


def generate_summary_report():
    """Generate summary statistics"""
    data = load_invoices()
    invoices = data.get("invoices", [])
    
    total_invoices = len(invoices)
    total_paid = sum(1 for inv in invoices if inv["status"] == "paid")
    total_pending = sum(1 for inv in invoices if inv["status"] == "pending")
    total_overdue = sum(1 for inv in invoices if inv["status"] == "overdue")
    total_cancelled = sum(1 for inv in invoices if inv["status"] == "cancelled")
    
    total_revenue = sum(inv["amount"] for inv in invoices if inv["status"] == "paid")
    pending_revenue = sum(inv["amount"] for inv in invoices if inv["status"] == "pending")
    
    avg_invoice = sum(inv["amount"] for inv in invoices) / total_invoices if total_invoices > 0 else 0
    
    report = {
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_invoices": total_invoices,
            "paid": total_paid,
            "pending": total_pending,
            "overdue": total_overdue,
            "cancelled": total_cancelled
        },
        "financials": {
            "total_revenue": total_revenue,
            "pending_revenue": pending_revenue,
            "average_invoice": round(avg_invoice, 2),
            "currency": "USDC"
        }
    }
    
    return report


def generate_revenue_report(start_date=None, end_date=None):
    """Generate revenue report for date range"""
    data = load_invoices()
    invoices = data.get("invoices", [])
    
    # Filter by date
    filtered = invoices
    if start_date:
        start = datetime.fromisoformat(start_date)
        filtered = [inv for inv in filtered if datetime.fromisoformat(inv["created_at"]) >= start]
    if end_date:
        end = datetime.fromisoformat(end_date)
        filtered = [inv for inv in filtered if datetime.fromisoformat(inv["created_at"]) <= end]
    
    # Group by month
    monthly = defaultdict(lambda: {"count": 0, "revenue": 0})
    
    for inv in filtered:
        if inv["status"] == "paid":
            month_key = inv["created_at"][:7]  # YYYY-MM
            monthly[month_key]["count"] += 1
            monthly[month_key]["revenue"] += inv["amount"]
    
    return {
        "generated_at": datetime.now().isoformat(),
        "period": {
            "start": start_date,
            "end": end_date
        },
        "monthly_breakdown": dict(sorted(monthly.items())),
        "total_paid": sum(inv["amount"] for inv in filtered if inv["status"] == "paid"),
        "total_invoices": len(filtered)
    }


def generate_outstanding_report():
    """Generate report of outstanding/pending payments"""
    data = load_invoices()
    invoices = data.get("invoices", [])
    
    now = datetime.now()
    pending = [inv for inv in invoices if inv["status"] == "pending"]
    overdue = [inv for inv in invoices if inv["status"] == "pending" and 
               datetime.fromisoformat(inv["due_date"]) < now]
    
    total_outstanding = sum(inv["amount"] for inv in pending)
    total_overdue = sum(inv["amount"] for inv in overdue)
    
    # Sort by due date
    pending_sorted = sorted(pending, key=lambda x: x["due_date"])
    
    return {
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_outstanding": total_outstanding,
            "total_overdue": total_overdue,
            "pending_count": len(pending),
            "overdue_count": len(overdue)
        },
        "pending_invoices": pending_sorted,
        "overdue_invoices": overdue
    }


def generate_client_report():
    """Generate report by client"""
    data = load_invoices()
    invoices = data.get("invoices", [])
    
    clients = defaultdict(lambda: {"invoices": [], "total": 0, "paid": 0})
    
    for inv in invoices:
        client = inv.get("client_name") or "Unknown"
        clients[client]["invoices"].append(inv)
        clients[client]["total"] += inv["amount"]
        if inv["status"] == "paid":
            clients[client]["paid"] += inv["amount"]
    
    return {
        "generated_at": datetime.now().isoformat(),
        "clients": {
            name: {
                "invoice_count": len(info["invoices"]),
                "total_billed": info["total"],
                "total_paid": info["paid"],
                "outstanding": info["total"] - info["paid"]
            }
            for name, info in clients.items()
        }
    }


def print_summary_report(report):
    """Print summary report in readable format"""
    print("\n" + "=" * 60)
    print("📊 INVOICE SUMMARY REPORT")
    print("=" * 60)
    
    summary = report["summary"]
    financials = report["financials"]
    
    print(f"\n📈 Invoice Statistics:")
    print(f"   Total Invoices: {summary['total_invoices']}")
    print(f"   ✅ Paid: {summary['paid']}")
    print(f"   ⏳ Pending: {summary['pending']}")
    print(f"   ⚠️  Overdue: {summary['overdue']}")
    print(f"   ❌ Cancelled: {summary['cancelled']}")
    
    print(f"\n💰 Financial Overview:")
    print(f"   Total Revenue: {financials['total_revenue']:,.2f} {financials['currency']}")
    print(f"   Pending Revenue: {financials['pending_revenue']:,.2f} {financials['currency']}")
    print(f"   Average Invoice: {financials['average_invoice']:,.2f} {financials['currency']}")
    
    print("\n" + "=" * 60)
    print(f"Generated: {report['generated_at'][:19]}")
    print("=" * 60)


def print_revenue_report(report):
    """Print revenue report"""
    print("\n" + "=" * 60)
    print("📈 REVENUE REPORT")
    print("=" * 60)
    
    period = report["period"]
    print(f"\nPeriod: {period['start'] or 'All time'} to {period['end'] or 'Now'}")
    
    print(f"\n📅 Monthly Breakdown:")
    for month, data in report["monthly_breakdown"].items():
        print(f"   {month}: {data['count']} invoices, {data['revenue']:,.2f} USDC")
    
    print(f"\n💰 Total Paid: {report['total_paid']:,.2f} USDC")
    print(f"📄 Total Invoices: {report['total_invoices']}")
    
    print("\n" + "=" * 60)


def print_outstanding_report(report):
    """Print outstanding payments report"""
    print("\n" + "=" * 60)
    print("⏳ OUTSTANDING PAYMENTS REPORT")
    print("=" * 60)
    
    summary = report["summary"]
    print(f"\n📊 Summary:")
    print(f"   Total Outstanding: {summary['total_outstanding']:,.2f} USDC")
    print(f"   Total Overdue: {summary['total_overdue']:,.2f} USDC")
    print(f"   Pending Count: {summary['pending_count']}")
    print(f"   Overdue Count: {summary['overdue_count']}")
    
    if report["overdue_invoices"]:
        print(f"\n⚠️  Overdue Invoices:")
        for inv in report["overdue_invoices"][:10]:  # Show first 10
            days_overdue = (datetime.now() - datetime.fromisoformat(inv["due_date"])).days
            print(f"   - {inv['id']}: {inv['amount']} USDC ({days_overdue} days overdue)")
    
    print("\n" + "=" * 60)


def export_report(report, filename, format_type):
    """Export report to file"""
    if format_type == "json":
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
    elif format_type == "csv":
        # Flatten for CSV
        if "pending_invoices" in report:
            data = report["pending_invoices"]
        elif "summary" in report:
            data = [report["summary"]]
        else:
            data = []
        
        if data:
            with open(filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
    
    print(f"✅ Report exported to: {filename}")


def main():
    parser = argparse.ArgumentParser(description="Financial Report Generator")
    parser.add_argument("--type", type=str, 
                        choices=["summary", "revenue", "outstanding", "clients"],
                        default="summary",
                        help="Report type")
    parser.add_argument("--start-date", type=str, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", type=str, help="End date (YYYY-MM-DD)")
    parser.add_argument("--export", type=str, choices=["json", "csv"], 
                        help="Export format")
    parser.add_argument("--output", type=str, help="Output filename")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    # Generate report
    if args.type == "summary":
        report = generate_summary_report()
        if args.json:
            print(json.dumps(report, indent=2))
        elif args.export:
            filename = args.output or f"summary_report_{datetime.now().strftime('%Y%m%d')}.{args.export}"
            export_report(report, filename, args.export)
        else:
            print_summary_report(report)
            
    elif args.type == "revenue":
        report = generate_revenue_report(args.start_date, args.end_date)
        if args.json:
            print(json.dumps(report, indent=2))
        elif args.export:
            filename = args.output or f"revenue_report_{datetime.now().strftime('%Y%m%d')}.{args.export}"
            export_report(report, filename, args.export)
        else:
            print_revenue_report(report)
            
    elif args.type == "outstanding":
        report = generate_outstanding_report()
        if args.json:
            print(json.dumps(report, indent=2))
        elif args.export:
            filename = args.output or f"outstanding_report_{datetime.now().strftime('%Y%m%d')}.{args.export}"
            export_report(report, filename, args.export)
        else:
            print_outstanding_report(report)
            
    elif args.type == "clients":
        report = generate_client_report()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("\n" + "=" * 60)
            print("👥 CLIENT REPORT")
            print("=" * 60)
            for client, info in report["clients"].items():
                print(f"\n{client}:")
                print(f"   Invoices: {info['invoice_count']}")
                print(f"   Total Billed: {info['total_billed']:,.2f} USDC")
                print(f"   Total Paid: {info['total_paid']:,.2f} USDC")
                print(f"   Outstanding: {info['outstanding']:,.2f} USDC")
            print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
