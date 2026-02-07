# USDC Payment Agent Skill

An OpenClaw skill for creating USDC invoices, verifying payments on Ethereum blockchain, and managing financial transactions with AI agents.

## 🎯 Features

- ✅ **Invoice Creation** - Create professional USDC invoices with unique payment addresses
- ✅ **Payment Verification** - Verify USDC transfers on Ethereum Sepolia testnet
- ✅ **Balance Checking** - Check wallet balances for ETH and USDC
- ✅ **Financial Reporting** - Generate summary, revenue, and outstanding payment reports
- ✅ **Overdue Tracking** - Automatically identify overdue invoices
- ✅ **Export Options** - Export data as JSON or CSV

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or copy the skill directory
cd usdc-payment-skill

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Set your environment variables:

```bash
export ALCHEMY_API_KEY="your_alchemy_api_key"
export CIRCLE_API_KEY="your_circle_api_key"  # Optional
```

Get your Alchemy API key at: https://alchemy.com

### 3. Create Your First Invoice

```bash
python scripts/create_invoice.py \
  --amount 100 \
  --description "Consulting services" \
  --due 7
```

## 📖 Usage Examples

### Invoice Management

```bash
# Create an invoice
python scripts/create_invoice.py --amount 500 --description "Web development" --client-name "Acme Corp"

# List all invoices
python scripts/create_invoice.py --list

# List pending invoices only
python scripts/create_invoice.py --list --status pending

# Get specific invoice
python scripts/create_invoice.py --get abc123

# Cancel an invoice
python scripts/create_invoice.py --cancel abc123

# Export to CSV
python scripts/create_invoice.py --export csv --output invoices.csv
```

### Payment Verification

```bash
# Verify a payment with transaction hash
python scripts/verify_payment.py --invoice-id abc123 --tx-hash 0x...

# Check for overdue invoices
python scripts/verify_payment.py --check-overdue

# Auto-check pending invoices
python scripts/verify_payment.py --auto-check

# Verify transaction only (no invoice update)
python scripts/verify_payment.py --tx-hash 0x... --verify-only
```

### Balance Checking

```bash
# Check all token balances
python scripts/check_balance.py --address 0x...

# Check USDC only
python scripts/check_balance.py --address 0x... --token USDC

# Detailed output
python scripts/check_balance.py --address 0x... --detailed
```

### Financial Reports

```bash
# Summary report
python scripts/generate_report.py --type summary

# Revenue report
python scripts/generate_report.py --type revenue --start-date 2024-01-01 --end-date 2024-12-31

# Outstanding payments
python scripts/generate_report.py --type outstanding

# Client report
python scripts/generate_report.py --type clients

# Export as JSON
python scripts/generate_report.py --type summary --export json
```

## 📁 Project Structure

```
usdc-payment-skill/
├── SKILL.md                      # OpenClaw skill definition
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── scripts/
│   ├── create_invoice.py         # Create and manage invoices
│   ├── verify_payment.py         # Verify blockchain payments
│   ├── check_balance.py          # Check wallet balances
│   └── generate_report.py        # Generate financial reports
├── references/
│   ├── usdc_api.md              # USDC contract reference
│   ├── circle_api.md            # Circle API documentation
│   └── payment_workflows.md     # Workflow examples
└── assets/
    └── data/                     # Invoice storage (created on first run)
        └── invoices.json
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ALCHEMY_API_KEY` | Yes* | Alchemy API key for blockchain access |
| `CIRCLE_API_KEY` | No | Circle Developer API key (optional) |

*Without Alchemy API key, the skill runs in demo/mock mode.

### Get Test USDC

1. Visit https://faucet.circle.com
2. Connect your wallet
3. Request test USDC on Sepolia

### Get Test ETH (for gas)

1. Visit https://sepoliafaucet.com
2. Enter your wallet address
3. Receive test ETH

## 🧪 Testing

Run the test suite:

```bash
# Create test invoice
python scripts/create_invoice.py --amount 10 --description "Test invoice" --due 1

# Check invoice created
python scripts/create_invoice.py --list

# Generate report
python scripts/generate_report.py --type summary

# Check balance (mock mode without API key)
python scripts/check_balance.py --address 0x1234567890abcdef1234567890abcdef12345678
```

## 🔗 Blockchain Details

- **Network**: Ethereum Sepolia Testnet
- **USDC Contract**: `0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238`
- **Decimals**: 6
- **Explorer**: https://sepolia.etherscan.io

## 📚 Documentation

- [USDC API Reference](references/usdc_api.md) - USDC contract details and integration
- [Circle API Reference](references/circle_api.md) - Circle Developer API guide
- [Payment Workflows](references/payment_workflows.md) - Common workflow examples

## 🎓 OpenClaw Integration

This skill is designed for OpenClaw AI agents. The `SKILL.md` file defines:

- **Name**: `usdc-payment-agent`
- **Description**: Create USDC invoices, verify payments, and track transactions
- **Commands**: All scripts are accessible via the `python scripts/` commands

## 🛡️ Security Notes

- Store private keys securely (use environment variables)
- Never commit API keys to version control
- Use testnet (Sepolia) for development
- Backup your `invoices.json` file regularly

## 🤝 Contributing

This skill was developed for the Moltbook Hackathon. Feel free to extend it with:

- Mainnet support
- Additional stablecoins (USDT, DAI)
- Webhook notifications
- Multi-signature support
- Invoice PDF generation
- Email notifications

## 📄 License

MIT License - Feel free to use for your own projects!

## 🏆 Moltbook Hackathon

- **Category**: Best OpenClaw Skill
- **Deadline**: February 8, 2026
- **Prize**: $10,000 USDC

---

Built with ❤️ for the OpenClaw community.
