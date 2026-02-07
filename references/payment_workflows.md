# Payment Workflows Guide

This guide covers common payment workflows using the USDC Payment Agent Skill.

## Workflow 1: Simple Invoice Payment

### Scenario
A client needs to pay for consulting services.

### Steps

1. **Create Invoice**
```bash
python scripts/create_invoice.py \
  --amount 500 \
  --description "Consulting services - February 2024" \
  --client-name "Acme Corp" \
  --client-email "billing@acme.com" \
  --due 14
```

2. **Share Payment Details**
Share the displayed payment address with the client along with:
- Invoice ID
- Amount: 500 USDC
- Due date

3. **Wait for Payment**
Client sends USDC to the provided address on Sepolia testnet.

4. **Verify Payment**
Once client provides transaction hash:
```bash
python scripts/verify_payment.py \
  --invoice-id abc123 \
  --tx-hash 0x...
```

5. **Confirm Receipt**
The invoice status is automatically updated to "paid".

## Workflow 2: Batch Invoice Management

### Scenario
Managing multiple invoices for different clients.

### Steps

1. **Create Multiple Invoices**
```bash
# Invoice 1
python scripts/create_invoice.py --amount 100 --description "Design work" --client-name "Client A"

# Invoice 2
python scripts/create_invoice.py --amount 250 --description "Development" --client-name "Client B"

# Invoice 3
python scripts/create_invoice.py --amount 500 --description "Consulting" --client-name "Client C"
```

2. **List All Pending Invoices**
```bash
python scripts/create_invoice.py --list --status pending
```

3. **Check Overdue Invoices**
```bash
python scripts/verify_payment.py --check-overdue
```

4. **Generate Weekly Report**
```bash
python scripts/generate_report.py --type outstanding
```

## Workflow 3: Automated Payment Verification

### Scenario
Regularly checking for incoming payments.

### Steps

1. **Check All Pending Invoices**
```bash
python scripts/create_invoice.py --list --status pending
```

2. **Auto-Verify Pending Payments**
```bash
python scripts/verify_payment.py --auto-check
```

This scans the blockchain for transfers to payment addresses and updates invoice statuses automatically.

3. **Review Updated Status**
```bash
python scripts/create_invoice.py --list --status paid
```

## Workflow 4: Financial Reporting

### Scenario
Monthly financial reconciliation.

### Steps

1. **Generate Summary Report**
```bash
python scripts/generate_report.py --type summary
```

2. **Export Revenue Data**
```bash
python scripts/generate_report.py \
  --type revenue \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --export csv \
  --output january_revenue.csv
```

3. **Check Outstanding Payments**
```bash
python scripts/generate_report.py --type outstanding
```

4. **Client Analysis**
```bash
python scripts/generate_report.py --type clients
```

## Workflow 5: Payment Reminders

### Scenario
Following up on overdue payments.

### Steps

1. **Identify Overdue Invoices**
```bash
python scripts/verify_payment.py --check-overdue
```

2. **Get Invoice Details**
```bash
python scripts/create_invoice.py --get <invoice_id>
```

3. **Send Reminder** (manual step)
Use the client email from the invoice data to send a payment reminder.

4. **Re-verify After Due Date Extension** (if needed)
```bash
python scripts/create_invoice.py --get <invoice_id>
# Note: Edit due date in invoices.json if extending
```

## Workflow 6: Multi-Currency Preparation

### Scenario
Preparing for future multi-currency support.

### Current Setup
Currently, all invoices are in USDC. The system is designed to support additional currencies:

```python
# In create_invoice.py
invoice = {
    "currency": "USDC",  # Future: ETH, BTC, etc.
    ...
}
```

### Future Enhancements
1. Add currency parameter to create_invoice.py
2. Update balance checking for multiple tokens
3. Add exchange rate conversion

## Workflow 7: Integration with External Systems

### Scenario
Integrating with accounting software or CRM.

### Export for QuickBooks/Xero
```bash
# Export all paid invoices
python scripts/create_invoice.py \
  --list \
  --status paid \
  --export csv \
  --output paid_invoices.csv
```

### JSON API Format
All invoice data is stored in JSON format at:
```
assets/data/invoices.json
```

This can be consumed by external systems via file read or API wrapper.

## Best Practices

### 1. Always Verify Payments
Don't rely solely on client claims. Always verify on blockchain:
```bash
python scripts/verify_payment.py --invoice-id <id> --tx-hash <hash>
```

### 2. Regular Reconciliation
Run weekly reports:
```bash
python scripts/generate_report.py --type outstanding
python scripts/verify_payment.py --check-overdue
```

### 3. Backup Invoice Data
The invoices.json file is critical. Back it up regularly:
```bash
cp assets/data/invoices.json backups/invoices-$(date +%Y%m%d).json
```

### 4. Test on Sepolia First
Always test payment flows on Sepolia testnet before mainnet:
- Get test USDC from https://faucet.circle.com
- Get test ETH from https://sepoliafaucet.com

### 5. Secure Private Keys
Never commit private keys to version control:
```bash
# Use environment variables
export PAYMENT_WALLET_PRIVATE_KEY="your_key_here"
```

## Troubleshooting

### Issue: Transaction not found
**Solution**: Ensure you're on the correct network (Sepolia vs Mainnet)

### Issue: Amount mismatch
**Solution**: USDC has 6 decimals. Check raw vs formatted amounts.

### Issue: Invoice not updating
**Solution**: Check invoice ID and ensure it exists in invoices.json

### Issue: Web3 connection failed
**Solution**: Verify ALCHEMY_API_KEY is set and valid

## Advanced: Custom Webhook Integration

For real-time notifications, implement a webhook server:

```python
from flask import Flask, request

app = Flask(__name__)

@app.route('/webhook/payment', methods=['POST'])
def handle_payment():
    data = request.json
    # Process incoming payment notification
    # Update invoice status
    return {'status': 'ok'}

if __name__ == '__main__':
    app.run(port=5000)
```

Connect this to Circle webhooks or blockchain event listeners.
