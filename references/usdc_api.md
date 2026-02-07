# USDC API Reference

## Overview

USDC (USD Coin) is a stablecoin pegged 1:1 to the US dollar. This reference covers using USDC on Ethereum testnet (Sepolia).

## USDC Contract Details

### Sepolia Testnet
- **Contract Address**: `0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238`
- **Token Symbol**: USDC
- **Decimals**: 6
- **Standard**: ERC-20

### Mainnet (for reference)
- **Contract Address**: `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`
- **Token Symbol**: USDC
- **Decimals**: 6

## ERC-20 Standard Functions

### balanceOf(address)
Returns the USDC balance of an address.

```solidity
function balanceOf(address account) external view returns (uint256)
```

**Returns**: Balance in smallest units (divide by 10^6 for USDC amount)

### transfer(to, amount)
Transfer USDC to another address.

```solidity
function transfer(address to, uint256 amount) external returns (bool)
```

**Parameters**:
- `to`: Recipient address
- `amount`: Amount in smallest units (multiply USDC by 10^6)

### transferFrom(from, to, amount)
Transfer USDC on behalf of another address (requires approval).

```solidity
function transferFrom(address from, address to, uint256 amount) external returns (bool)
```

### approve(spender, amount)
Approve another address to spend USDC.

```solidity
function approve(address spender, uint256 amount) external returns (bool)
```

### allowance(owner, spender)
Check how much an address is approved to spend.

```solidity
function allowance(address owner, address spender) external view returns (uint256)
```

## Transfer Event

When USDC is transferred, this event is emitted:

```solidity
event Transfer(address indexed from, address indexed to, uint256 value)
```

**Event Signature Hash**: `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef`

## Python Web3 Integration

### Check Balance
```python
from web3 import Web3

USDC_CONTRACT = "0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238"
USDC_ABI = [...]  # ERC20 ABI

w3 = Web3(Web3.HTTPProvider("https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY"))
contract = w3.eth.contract(address=USDC_CONTRACT, abi=USDC_ABI)

balance_raw = contract.functions.balanceOf(address).call()
balance_usdc = balance_raw / 10**6
```

### Send USDC
```python
# Build transaction
tx = contract.functions.transfer(
    to_address,
    amount_usdc * 10**6  # Convert to smallest units
).build_transaction({
    'from': sender_address,
    'nonce': w3.eth.get_transaction_count(sender_address),
    'gas': 100000,
    'gasPrice': w3.to_wei('50', 'gwei')
})

# Sign and send
signed = w3.eth.account.sign_transaction(tx, private_key)
tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
```

## Blockchain Explorers

### Sepolia Testnet
- **Etherscan**: https://sepolia.etherscan.io
- **Blockscout**: https://eth-sepolia.blockscout.com

### Viewing Transactions
To view a USDC transaction, append the tx hash to:
```
https://sepolia.etherscan.io/tx/<TRANSACTION_HASH>
```

### Viewing Addresses
To view a wallet's USDC balance:
```
https://sepolia.etherscan.io/token/0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238?a=<ADDRESS>
```

## Test USDC Faucets

1. **Circle Faucet**: https://faucet.circle.com
   - Requires Circle Developer account
   - Provides test USDC on Sepolia

2. **Alchemy Faucet**: https://sepoliafaucet.com
   - Provides test ETH for gas fees

## Gas Fees

USDC transfers on Ethereum require gas paid in ETH:
- **Typical Gas Limit**: 65,000 - 100,000
- **Gas Price**: Varies (check ethgasstation.info)

## Common Issues

### Insufficient Balance
Ensure the sender has enough USDC balance (not just ETH for gas).

### Insufficient Allowance
For `transferFrom`, ensure the spender has been approved for sufficient amount.

### Wrong Decimals
Always multiply/divide by 10^6 for USDC amounts (not 10^18 like ETH).

## Resources

- [USDC Developer Documentation](https://developers.circle.com/stablecoins)
- [EIP-20 Token Standard](https://eips.ethereum.org/EIPS/eip-20)
- [Web3.py Documentation](https://web3py.readthedocs.io/)
