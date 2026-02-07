# Circle Developer API Reference

## Overview

Circle provides APIs for managing USDC payments, wallets, and transactions. This reference covers the key endpoints for the hackathon project.

## Getting Started

### 1. Sign Up
Create a developer account at: https://developers.circle.com

### 2. API Keys
Generate API keys from the developer console:
- Sandbox key for testing
- Production key for live transactions

### 3. Base URLs
- **Sandbox**: `https://api-sandbox.circle.com`
- **Production**: `https://api.circle.com`

## Authentication

All API requests require an `Authorization` header:

```http
Authorization: Bearer YOUR_API_KEY
```

## Key Endpoints

### Wallets

#### Create Wallet
```http
POST /v1/wallets
Content-Type: application/json
Authorization: Bearer {token}

{
  "idempotencyKey": "unique-key-123",
  "description": "Payment wallet"
}
```

#### Get Wallet
```http
GET /v1/wallets/{walletId}
Authorization: Bearer {token}
```

#### List Wallets
```http
GET /v1/wallets
Authorization: Bearer {token}
```

### Wallet Balances

#### Get Balances
```http
GET /v1/wallets/{walletId}/balances
Authorization: Bearer {token}
```

**Response**:
```json
{
  "data": {
    "available": [
      {
        "amount": "1000.00",
        "currency": "USDC"
      }
    ]
  }
}
```

### Transfers

#### Create Transfer
```http
POST /v1/transfers
Content-Type: application/json
Authorization: Bearer {token}

{
  "idempotencyKey": "unique-key-456",
  "source": {
    "type": "wallet",
    "id": "source-wallet-id"
  },
  "destination": {
    "type": "wallet",
    "id": "destination-wallet-id"
  },
  "amount": {
    "amount": "100.00",
    "currency": "USDC"
  }
}
```

#### Get Transfer
```http
GET /v1/transfers/{transferId}
Authorization: Bearer {token}
```

#### List Transfers
```http
GET /v1/transfers
Authorization: Bearer {token}
```

### Blockchain Addresses

#### Create Address
```http
POST /v1/wallets/{walletId}/addresses
Content-Type: application/json
Authorization: Bearer {token}

{
  "currency": "USDC",
  "chain": "ETH"
}
```

#### Get Deposits
```http
GET /v1/wallets/{walletId}/deposits
Authorization: Bearer {token}
```

## Python SDK

### Installation
```bash
pip install circle-sdk
```

### Usage
```python
from circle import Circle

circle = Circle(api_key="your_api_key", environment="sandbox")

# Create wallet
wallet = circle.wallets.create(
    idempotency_key="unique-key",
    description="Invoice payments"
)

# Get balance
balance = circle.wallets.get_balance(wallet_id="wallet-id")
print(balance.available)

# Create transfer
transfer = circle.transfers.create(
    idempotency_key="unique-key",
    source={"type": "wallet", "id": "source-id"},
    destination={"type": "wallet", "id": "dest-id"},
    amount={"amount": "100.00", "currency": "USDC"}
)
```

## Webhooks

Circle supports webhooks for real-time notifications:

### Events
- `transfer.created`
- `transfer.updated`
- `transfer.completed`
- `transfer.failed`
- `deposit.confirmed`

### Webhook Payload
```json
{
  "id": "event-id",
  "type": "transfer.completed",
  "data": {
    "id": "transfer-id",
    "amount": {
      "amount": "100.00",
      "currency": "USDC"
    },
    "status": "complete"
  }
}
```

## Error Handling

### Common Error Codes
- `400` - Bad Request
- `401` - Unauthorized (invalid API key)
- `404` - Resource not found
- `409` - Conflict (idempotency key reuse)
- `429` - Rate limit exceeded
- `500` - Internal server error

### Error Response
```json
{
  "code": 400,
  "message": "Invalid request",
  "errors": [
    {
      "field": "amount",
      "message": "Must be greater than 0"
    }
  ]
}
```

## Rate Limits

- **Default**: 100 requests per second
- **Burst**: 200 requests

## Idempotency

Always include `idempotencyKey` for write operations to prevent duplicates:

```python
import uuid

idempotency_key = str(uuid.uuid4())
```

## Testing

Use the sandbox environment for all development:
- Test USDC can be obtained from Circle's faucet
- No real money is involved
- All transactions are simulated

## Resources

- [Circle Developer Portal](https://developers.circle.com)
- [API Reference](https://developers.circle.com/docs)
- [Python SDK](https://github.com/circlefin/circle-sdk-python)
- [Developer Discord](https://discord.gg/circle)
