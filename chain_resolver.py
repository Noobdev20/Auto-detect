#!/usr/bin/env python3
"""
Chain Confusion Resolver
Takes a transaction hash and explains what happened in human-friendly terms.
"""

import requests
import sys
from typing import Dict, Optional, List, Tuple
from decimal import Decimal
from dataclasses import dataclass


@dataclass
class TransactionInfo:
    """Structured transaction information"""
    chain: str
    hash: str
    sender: str
    receiver: str
    value_eth: Decimal
    gas_used: int
    gas_price: Decimal
    fee_eth: Decimal
    status: str  # "success" or "failed"
    tokens_sent: List[Dict]
    tokens_received: List[Dict]
    contract_interactions: List[str]
    error_message: Optional[str] = None


class ChainDetector:
    """Detects which blockchain a transaction belongs to"""
    
    CHAIN_RPC_ENDPOINTS = {
        'ethereum': 'https://eth.llamarpc.com',
        'arbitrum': 'https://arb1.arbitrum.io/rpc',
        'optimism': 'https://mainnet.optimism.io',
        'polygon': 'https://polygon-rpc.com',
        'base': 'https://mainnet.base.org',
        'bsc': 'https://bsc-dataseed.binance.org',
        'avalanche': 'https://avalanche.public-rpc.com',
        'fantom': 'https://rpc.ftm.tools',
        'zksync_era': 'https://mainnet.era.zksync.io',
        'linea': 'https://rpc.linea.build',
        'scroll': 'https://rpc.scroll.io',
        'mantle': 'https://rpc.mantle.xyz',
        'gnosis': 'https://rpc.gnosischain.com',
    }
    
    @staticmethod
    def validate_tx_hash(tx_hash: str) -> tuple[bool, Optional[str]]:
        """Validate transaction hash format"""
        if not tx_hash:
            return False, "Transaction hash cannot be empty."
        
        tx_hash = tx_hash.strip()
        
        if not tx_hash.startswith('0x'):
            return False, "Transaction hash must start with '0x'."
        
        if len(tx_hash) != 66:
            return False, f"Transaction hash must be 66 characters long (got {len(tx_hash)})."
        
        try:
            int(tx_hash, 16)
        except ValueError:
            return False, "Transaction hash contains invalid hexadecimal characters."
        
        return True, None
    
    @staticmethod
    def detect_chain(tx_hash: str) -> Tuple[str, Optional[str]]:
        """
        Try to detect chain by attempting to fetch transaction from each chain.
        Returns (chain_name, error_message)
        """
        # Validate hash first
        is_valid, error = ChainDetector.validate_tx_hash(tx_hash)
        if not is_valid:
            return 'unknown', error
        
        for chain_name, rpc_url in ChainDetector.CHAIN_RPC_ENDPOINTS.items():
            try:
                payload = {
                    "jsonrpc": "2.0",
                    "method": "eth_getTransactionByHash",
                    "params": [tx_hash],
                    "id": 1
                }
                response = requests.post(rpc_url, json=payload, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if data.get('result') and data['result'] is not None:
                        return chain_name, None
            except requests.exceptions.Timeout:
                continue
            except requests.exceptions.RequestException:
                continue
            except Exception:
                continue
        
        return 'unknown', "Could not find this transaction on any supported chain. Please verify the transaction hash is correct."


class TransactionFetcher:
    """Fetches transaction data from RPC endpoints and blockchain explorers"""
    
    RPC_ENDPOINTS = {
        'ethereum': 'https://eth.llamarpc.com',
        'arbitrum': 'https://arb1.arbitrum.io/rpc',
        'optimism': 'https://mainnet.optimism.io',
        'polygon': 'https://polygon-rpc.com',
        'base': 'https://mainnet.base.org',
        'bsc': 'https://bsc-dataseed.binance.org',
        'avalanche': 'https://avalanche.public-rpc.com',
        'fantom': 'https://rpc.ftm.tools',
        'zksync_era': 'https://mainnet.era.zksync.io',
        'linea': 'https://rpc.linea.build',
        'scroll': 'https://rpc.scroll.io',
        'mantle': 'https://rpc.mantle.xyz',
        'gnosis': 'https://rpc.gnosischain.com',
    }
    
    EXPLORER_APIS = {
        'ethereum': {
            'base_url': 'https://api.etherscan.io/api',
            'api_key': None  # Optional - works without API key for basic queries
        },
        'arbitrum': {
            'base_url': 'https://api.arbiscan.io/api',
            'api_key': None
        },
        'optimism': {
            'base_url': 'https://api-optimistic.etherscan.io/api',
            'api_key': None
        },
        'polygon': {
            'base_url': 'https://api.polygonscan.com/api',
            'api_key': None
        },
        'base': {
            'base_url': 'https://api.basescan.org/api',
            'api_key': None
        },
        'bsc': {
            'base_url': 'https://api.bscscan.com/api',
            'api_key': None
        }
    }
    
    @staticmethod
    def wei_to_eth(wei: str) -> Decimal:
        """Convert wei to ETH"""
        return Decimal(wei) / Decimal(10 ** 18)
    
    @staticmethod
    def hex_to_int(hex_str: str) -> int:
        """Convert hex string to integer"""
        if not hex_str or hex_str == '0x':
            return 0
        return int(hex_str, 16)
    
    def rpc_call(self, rpc_url: str, method: str, params: List) -> Tuple[Optional[Dict], Optional[str]]:
        """Make an RPC call. Returns (result, error_message)"""
        try:
            payload = {
                "jsonrpc": "2.0",
                "method": method,
                "params": params,
                "id": 1
            }
            response = requests.post(rpc_url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('error'):
                    return None, f"RPC error: {data['error'].get('message', 'Unknown error')}"
                return data.get('result'), None
            else:
                return None, f"Network error: HTTP {response.status_code}"
        except requests.exceptions.Timeout:
            return None, "Request timed out. The network may be slow or unavailable."
        except requests.exceptions.ConnectionError:
            return None, "Could not connect to the blockchain network. Please check your internet connection."
        except Exception as e:
            return None, f"Unexpected error: {str(e)}"
    
    def fetch_transaction(self, tx_hash: str, chain: str) -> Tuple[Optional[TransactionInfo], Optional[str]]:
        """Fetch transaction details using RPC. Returns (TransactionInfo, error_message)"""
        if chain not in self.RPC_ENDPOINTS:
            return None, f"Unsupported chain: {chain}"
        
        rpc_url = self.RPC_ENDPOINTS[chain]
        
        # Fetch transaction and receipt via RPC
        tx, tx_error = self.rpc_call(rpc_url, "eth_getTransactionByHash", [tx_hash])
        if tx_error:
            return None, f"Failed to fetch transaction: {tx_error}"
        
        receipt, receipt_error = self.rpc_call(rpc_url, "eth_getTransactionReceipt", [tx_hash])
        if receipt_error:
            return None, f"Failed to fetch transaction receipt: {receipt_error}"
        
        if not tx or not receipt:
            return None, "Transaction not found. It may not exist or may not be confirmed yet."
        
        # Parse transaction
        gas_used = self.hex_to_int(receipt.get('gasUsed', '0x0'))
        gas_price = self.hex_to_int(tx.get('gasPrice', '0x0'))
        
        # Handle EIP-1559 transactions (maxFeePerGas)
        if 'maxFeePerGas' in tx:
            gas_price = self.hex_to_int(tx.get('maxFeePerGas', '0x0'))
        
        fee_wei = gas_used * gas_price
        fee_eth = self.wei_to_eth(str(fee_wei))
        
        value_wei = self.hex_to_int(tx.get('value', '0x0'))
        value_eth = self.wei_to_eth(str(value_wei))
        
        status = 'success' if receipt.get('status') == '0x1' else 'failed'
        
        sender = tx.get('from', 'Unknown').lower()
        receiver = tx.get('to', 'Unknown').lower() if tx.get('to') else 'Unknown'
        
        # Parse logs for token transfers (ERC20 Transfer events)
        tokens_sent = []
        tokens_received = []
        contract_interactions = set()
        
        if receipt.get('logs'):
            for log in receipt['logs']:
                # ERC20 Transfer event signature: Transfer(address,address,uint256)
                # Topic 0: 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef
                if len(log.get('topics', [])) == 3:
                    transfer_signature = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
                    if log['topics'][0].lower() == transfer_signature.lower():
                        from_addr = '0x' + log['topics'][1][-40:]
                        to_addr = '0x' + log['topics'][2][-40:]
                        token_amount = self.hex_to_int(log.get('data', '0x0'))
                        token_contract = log.get('address', '').lower()
                        
                        # Try to get token info from explorer API
                        token_symbol = 'Unknown Token'
                        token_decimals = 18
                        
                        token_info = {
                            'symbol': token_symbol,
                            'amount': str(token_amount),
                            'decimals': token_decimals,
                            'from': from_addr,
                            'to': to_addr,
                            'contract': token_contract
                        }
                        
                        # Categorize as sent or received based on sender address
                        if from_addr.lower() == sender:
                            tokens_sent.append(token_info)
                        elif to_addr.lower() == sender:
                            tokens_received.append(token_info)
                        # If neither matches sender, it's an internal transfer (e.g., DEX swap)
                        # We don't track these separately as they're part of contract interactions
                
                # Track contract interactions
                if log.get('address'):
                    contract_interactions.add(log['address'].lower())
        
        # Add receiver to contract interactions if it's a contract
        if receiver != 'Unknown' and receiver:
            contract_interactions.add(receiver)
        
        try:
            return TransactionInfo(
                chain=chain,
                hash=tx_hash,
                sender=sender,
                receiver=receiver,
                value_eth=value_eth,
                gas_used=gas_used,
                gas_price=self.wei_to_eth(str(gas_price)),
                fee_eth=fee_eth,
                status=status,
                tokens_sent=tokens_sent,
                tokens_received=tokens_received,
                contract_interactions=list(contract_interactions)
            ), None
        except Exception as e:
            return None, f"Error parsing transaction data: {str(e)}"


class TransactionExplainer:
    """Generates human-readable explanations of transactions"""
    
    CHAIN_DISPLAY_NAMES = {
        'ethereum': 'Ethereum',
        'arbitrum': 'Arbitrum',
        'optimism': 'Optimism',
        'polygon': 'Polygon',
        'base': 'Base',
        'bsc': 'Binance Smart Chain',
        'avalanche': 'Avalanche',
        'fantom': 'Fantom',
        'zksync_era': 'zkSync Era',
        'linea': 'Linea',
        'scroll': 'Scroll',
        'mantle': 'Mantle',
        'gnosis': 'Gnosis Chain'
    }
    
    def format_address(self, address: str) -> str:
        """Format address for display"""
        if len(address) > 10:
            return f"{address[:6]}...{address[-4]}"
        return address
    
    def format_amount(self, amount: Decimal, decimals: int = 18) -> str:
        """Format token amount"""
        if amount == 0:
            return "0"
        if amount < Decimal('0.0001'):
            return f"{amount:.8f}"
        return f"{amount:.4f}"
    
    def explain(self, tx_info: TransactionInfo) -> str:
        """Generate human-readable explanation"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        explanation_parts = []
        
        # Chain and status
        status_text = "succeeded" if tx_info.status == 'success' else "FAILED"
        explanation_parts.append(f"Transaction {status_text} on {chain_name}.")
        explanation_parts.append("")
        
        # Sender and receiver
        sender_short = self.format_address(tx_info.sender)
        receiver_short = self.format_address(tx_info.receiver)
        
        # ETH movement
        if tx_info.value_eth > 0:
            eth_amount = self.format_amount(tx_info.value_eth)
            explanation_parts.append(
                f"You sent {eth_amount} ETH from {sender_short} to {receiver_short}."
            )
        else:
            explanation_parts.append(
                f"Transaction from {sender_short} to {receiver_short}."
            )
        
        # Token transfers - sent
        if tx_info.tokens_sent:
            explanation_parts.append("\nTokens sent:")
            for token in tx_info.tokens_sent:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                to_addr = self.format_address(token['to'])
                explanation_parts.append(
                    f"  • {formatted_amount} {token['symbol']} → {to_addr}"
                )
        
        # Token transfers - received
        if tx_info.tokens_received:
            explanation_parts.append("\nTokens received:")
            for token in tx_info.tokens_received:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                from_addr = self.format_address(token['from'])
                explanation_parts.append(
                    f"  • {formatted_amount} {token['symbol']} ← {from_addr}"
                )
        
        # Contract interactions
        if tx_info.contract_interactions and len(tx_info.contract_interactions) > 0:
            if tx_info.receiver != 'Unknown' and tx_info.receiver in tx_info.contract_interactions:
                contract_addr = self.format_address(tx_info.receiver)
                explanation_parts.append(f"\nThis transaction interacted with contract {contract_addr}.")
            elif len(tx_info.contract_interactions) == 1:
                contract_addr = self.format_address(tx_info.contract_interactions[0])
                explanation_parts.append(f"\nThis transaction interacted with contract {contract_addr}.")
            elif len(tx_info.contract_interactions) > 1:
                explanation_parts.append(f"\nThis transaction interacted with {len(tx_info.contract_interactions)} contracts.")
        
        # Fees
        fee_formatted = self.format_amount(tx_info.fee_eth)
        explanation_parts.append(f"\nGas fees paid: {fee_formatted} ETH ({tx_info.gas_used:,} gas units used).")
        
        # Failure details
        if tx_info.status == 'failed':
            explanation_parts.append("\n⚠️  WARNING: This transaction failed or was reverted.")
            explanation_parts.append("No funds were transferred, but gas fees were still paid.")
            if tx_info.error_message:
                explanation_parts.append(f"Error: {tx_info.error_message}")
        
        # Summary
        explanation_parts.append("\n" + "-" * 60)
        explanation_parts.append("WHAT THIS MEANS FOR YOU:")
        
        if tx_info.status == 'success':
            if tx_info.value_eth > 0:
                explanation_parts.append(
                    f"✓ Your {self.format_amount(tx_info.value_eth)} ETH transfer completed successfully."
                )
            if tx_info.tokens_sent:
                explanation_parts.append(
                    f"✓ You sent {len(tx_info.tokens_sent)} token transfer(s)."
                )
            if tx_info.tokens_received:
                explanation_parts.append(
                    f"✓ You received {len(tx_info.tokens_received)} token transfer(s)."
                )
            if not tx_info.value_eth and not tx_info.tokens_sent and not tx_info.tokens_received:
                explanation_parts.append(
                    "✓ Your transaction completed successfully (likely a contract interaction)."
                )
            explanation_parts.append(f"✓ You paid {fee_formatted} ETH in gas fees.")
        else:
            explanation_parts.append(
                "✗ This transaction failed. No funds were transferred."
            )
            explanation_parts.append(f"✗ You still paid {fee_formatted} ETH in gas fees (fees are charged even for failed transactions).")
        
        return "\n".join(explanation_parts)
    
    def generate_one_line_summary(self, tx_info: TransactionInfo) -> str:
        """Generate a concise one-line plain-English summary"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        parts = []
        
        # Status
        if tx_info.status == 'failed':
            parts.append("This transaction failed")
        else:
            parts.append("This transaction succeeded")
        
        # ETH movement
        if tx_info.value_eth > 0:
            eth_amount = self.format_amount(tx_info.value_eth)
            sender_short = self.format_address(tx_info.sender)
            receiver_short = self.format_address(tx_info.receiver)
            parts.append(f"on {chain_name}: {sender_short} sent {eth_amount} ETH to {receiver_short}")
        else:
            parts.append(f"on {chain_name}")
        
        # Token movements
        token_actions = []
        if tx_info.tokens_sent:
            for token in tx_info.tokens_sent:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                token_actions.append(f"sent {formatted_amount} {token['symbol']}")
        
        if tx_info.tokens_received:
            for token in tx_info.tokens_received:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                token_actions.append(f"received {formatted_amount} {token['symbol']}")
        
        if token_actions:
            parts.append("and " + ", ".join(token_actions))
        
        # Fees
        fee_formatted = self.format_amount(tx_info.fee_eth)
        parts.append(f"with {fee_formatted} ETH in gas fees")
        
        # Final status
        if tx_info.status == 'success':
            parts.append("— everything completed successfully.")
        else:
            parts.append("— the transaction was reverted and no funds were transferred.")
        
        return " ".join(parts)


def copy_to_clipboard(text: str) -> bool:
    """Copy text to clipboard. Returns True if successful."""
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except ImportError:
        return False
    except Exception:
        return False


def export_to_file(text: str, filename: str, format: str = 'txt') -> bool:
    """Export text to file. Returns True if successful."""
    try:
        if format == 'md':
            if not filename.endswith('.md'):
                filename += '.md'
        elif format == 'txt':
            if not filename.endswith('.txt'):
                filename += '.txt'
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(text)
        return True
    except Exception as e:
        print(f"Error exporting to file: {e}")
        return False


def main():
    """Main application entry point"""
    print("=" * 60)
    print("Chain Confusion Resolver")
    print("=" * 60)
    
    # Check if transaction hash was provided as command-line argument
    if len(sys.argv) > 1:
        tx_hash = sys.argv[1].strip()
        print(f"\nAnalyzing transaction: {tx_hash}\n")
    else:
        print("\nPlease enter a transaction hash to analyze:")
        tx_hash = input("Transaction hash: ").strip()
    
    if not tx_hash:
        print("\n❌ Error: No transaction hash provided.")
        print("\nUsage: python chain_resolver.py <transaction_hash>")
        print("   or: python chain_resolver.py")
        print("       (then enter hash when prompted)")
        return
    
    # Validate hash format
    is_valid, error = ChainDetector.validate_tx_hash(tx_hash)
    if not is_valid:
        print(f"\n❌ Error: {error}")
        return
    
    print("\n🔍 Detecting chain...")
    chain, error = ChainDetector.detect_chain(tx_hash)
    
    if chain == 'unknown':
        print(f"\n❌ Error: {error or 'Could not detect which chain this transaction belongs to.'}")
        return
    
    chain_display = TransactionExplainer.CHAIN_DISPLAY_NAMES.get(chain, chain.capitalize())
    print(f"✓ Detected chain: {chain_display}\n")
    
    print("📡 Fetching transaction details...")
    fetcher = TransactionFetcher()
    tx_info, error = fetcher.fetch_transaction(tx_hash, chain)
    
    if not tx_info:
        print(f"\n❌ Error: {error or 'Could not fetch transaction details.'}")
        return
    
    print("✓ Transaction details fetched successfully\n")
    
    print("=" * 60)
    print("TRANSACTION EXPLANATION")
    print("=" * 60 + "\n")
    
    explainer = TransactionExplainer()
    explanation = explainer.explain(tx_info)
    one_line_summary = explainer.generate_one_line_summary(tx_info)
    
    print(explanation)
    
    print("\n" + "=" * 60)
    print("ONE-LINE SUMMARY")
    print("=" * 60)
    print(one_line_summary)
    print("=" * 60)
    
    # Offer clipboard and export options
    print("\n💡 Options:")
    print("  [1] Copy summary to clipboard")
    print("  [2] Export to file (.txt)")
    print("  [3] Export to file (.md)")
    print("  [4] Skip")
    
    try:
        choice = input("\nEnter choice (1-4, default: 4): ").strip() or "4"
        
        full_text = explanation + "\n\n" + "=" * 60 + "\nONE-LINE SUMMARY\n" + "=" * 60 + "\n" + one_line_summary
        
        if choice == "1":
            if copy_to_clipboard(one_line_summary):
                print("✓ Summary copied to clipboard!")
            else:
                print("⚠️  Could not copy to clipboard. Install pyperclip: pip install pyperclip")
        elif choice == "2":
            filename = input("Enter filename (without extension): ").strip() or "transaction_summary"
            if export_to_file(full_text, filename, 'txt'):
                print(f"✓ Exported to {filename}.txt")
            else:
                print("❌ Failed to export file.")
        elif choice == "3":
            filename = input("Enter filename (without extension): ").strip() or "transaction_summary"
            if export_to_file(full_text, filename, 'md'):
                print(f"✓ Exported to {filename}.md")
            else:
                print("❌ Failed to export file.")
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\n⚠️  Error with options: {e}")


if __name__ == "__main__":
    main()
