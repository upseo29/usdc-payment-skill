# USDC API Reference

## Overview

USDC (USD Coin) is a stablecoin pegged 1:1 to USD. On testnet, we use USDC with no real value for testing.

## Testnet Details

- **Network**: Ethereum Goerli or Sepolia
- **USDC Contract (Goerli)**: `0x07865c6E87B9F70255377e024ace6630C1Eaa37F`
- **Decimals**: 6

## API Endpoints

### Get Balance
```
GET https://api-goerli.etherscan.io/api
  ?module=account
  &action=tokenbalance
  &contractaddress=0x07865c6E87B9F70255377e024ace6630C1Eaa37F
  &address=<wallet_address>
  &tag=latest
```

### Get Transactions
```
GET https://api-goerli.etherscan.io/api
  ?module=account
  &action=tokentx
  &contractaddress=0x07865c6E87B9F70255377e024ace6630C1Eaa37F
  &address=<wallet_address>
  &page=1
  &offset=100
```

## Python Example

```python
import requests

USDC_CONTRACT = "0x07865c6E87B9F70255377e024ace6630C1Eaa37F"

def get_usdc_balance(address):
    url = "https://api-goerli.etherscan.io/api"
    params = {
        "module": "account",
        "action": "tokenbalance",
        "contractaddress": USDC_CONTRACT,
        "address": address,
        "tag": "latest"
    }
    response = requests.get(url, params=params)
    data = response.json()
    
    if data["status"] == "1":
        balance = int(data["result"]) / 10**6  # USDC has 6 decimals
        return balance
    return 0
```

## Resources

- [Circle Developer Docs](https://developers.circle.com/)
- [Etherscan API](https://etherscan.io/apis)
- [USDC Contract](https://etherscan.io/token/0xa0b86a33e6d56c4d2d6b19c46ed7c41db5cb71c2)
