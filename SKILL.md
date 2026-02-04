---
name: usdc-payment-agent
description: Create USDC invoices, verify payments, and track transactions for AI agents. Use when you need to request USDC payment, verify payment receipt, or manage financial transactions with USDC.
---

# USDC Payment Agent

This skill enables AI agents to handle USDC payments seamlessly on Ethereum testnet (Sepolia).

## Quick Start

### Create Invoice
```bash
python scripts/create_invoice.py --amount 100 --description "Consulting fee" --due 7
```

### List All Invoices
```bash
python scripts/create_invoice.py --list
```

### Verify Payment
```bash
python scripts/verify_payment.py --invoice-id <id> --tx-hash <hash>
```

### Check Balance
```bash
python scripts/check_balance.py --address <wallet_address>
```

### Generate Report
```bash
python scripts/generate_report.py --type summary
```

### Check for Overdue Invoices
```bash
python scripts/verify_payment.py --check-overdue
```

## Workflows

### Requesting Payment
1. Create invoice with amount and description: `python scripts/create_invoice.py --amount 100 --description "Service fee"`
2. Share payment address with payer (displayed after creation)
3. Wait for payment
4. Verify transaction when received: `python scripts/verify_payment.py --invoice-id <id> --tx-hash <hash>`

### Tracking Payments
1. List all pending invoices: `python scripts/create_invoice.py --list --status pending`
2. Check status of specific invoice: `python scripts/create_invoice.py --get <invoice_id>`
3. Generate payment report: `python scripts/generate_report.py`

### Automated Payment Monitoring
1. Check for overdue invoices: `python scripts/verify_payment.py --check-overdue`
2. Auto-verify pending payments: `python scripts/verify_payment.py --auto-check`

## Configuration

Set these environment variables:
- `ALCHEMY_API_KEY` - Your Alchemy API key for blockchain access
- `CIRCLE_API_KEY` - Your Circle Developer API key (optional)
- `PAYMENT_WALLET_PRIVATE_KEY` - Private key for generating payment addresses (keep secure!)

## API Reference

See `references/` for detailed API documentation:
- `usdc_api.md` - USDC contract details
- `circle_api.md` - Circle Developer API guide
- `payment_workflows.md` - Advanced workflow examples

## USDC on Sepolia Testnet

- **Contract Address**: `0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238`
- **Decimals**: 6
- **Block Explorer**: https://sepolia.etherscan.io
- **Faucet**: https://faucet.circle.com (for test USDC)

## Features

- ✅ Create and manage USDC invoices
- ✅ Verify payments on Ethereum blockchain
- ✅ Track payment status
- ✅ Generate financial reports
- ✅ Check wallet balances
- ✅ Identify overdue invoices
- ✅ Auto-verify pending transactions
- ✅ JSON and CSV export
