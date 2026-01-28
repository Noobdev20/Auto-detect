#!/usr/bin/env python3
"""
API Response Rewriter
Transforms raw blockchain transaction data into human-friendly explanations.
"""

from typing import Dict, List, Optional
from decimal import Decimal
from chain_resolver import TransactionInfo, TransactionExplainer


class ResponseRewriter:
    """Rewrites transaction data into human-friendly API responses"""
    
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
    
    def format_amount(self, amount: Decimal, decimals: int = 18) -> str:
        """Format token amount for display"""
        if amount == 0:
            return "0"
        if amount < Decimal('0.0001'):
            return f"{amount:.8f}".rstrip('0').rstrip('.')
        return f"{amount:.4f}".rstrip('0').rstrip('.')
    
    def format_address(self, address: str) -> str:
        """Format address for display"""
        if len(address) > 10:
            return f"{address[:6]}...{address[-4]}"
        return address
    
    def generate_headline(self, tx_info: TransactionInfo) -> str:
        """Generate one-sentence verdict"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        if tx_info.status == 'failed':
            return f"Your transaction on {chain_name} was unsuccessful and has been reverted."
        
        if tx_info.value_eth > 0:
            eth_amount = self.format_amount(tx_info.value_eth)
            return f"You successfully sent {eth_amount} ETH on {chain_name}."
        
        if tx_info.tokens_sent or tx_info.tokens_received:
            return f"Your token transfer on {chain_name} completed successfully."
        
        return f"Your transaction on {chain_name} completed successfully."
    
    def generate_one_line_summary(self, tx_info: TransactionInfo) -> str:
        """Generate extremely concise explanation"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        if tx_info.status == 'failed':
            fee_formatted = self.format_amount(tx_info.fee_eth)
            return f"Transaction failed on {chain_name}. No funds moved, but you paid {fee_formatted} ETH in gas fees."
        
        parts = []
        
        if tx_info.value_eth > 0:
            eth_amount = self.format_amount(tx_info.value_eth)
            receiver_short = self.format_address(tx_info.receiver)
            parts.append(f"sent {eth_amount} ETH to {receiver_short}")
        
        if tx_info.tokens_sent:
            for token in tx_info.tokens_sent:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                parts.append(f"sent {formatted_amount} {token['symbol']}")
        
        if tx_info.tokens_received:
            for token in tx_info.tokens_received:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                parts.append(f"received {formatted_amount} {token['symbol']}")
        
        fee_formatted = self.format_amount(tx_info.fee_eth)
        
        if parts:
            action = ", ".join(parts)
            return f"On {chain_name}, you {action}. Gas fees: {fee_formatted} ETH."
        else:
            return f"Transaction on {chain_name} completed. Gas fees: {fee_formatted} ETH."
    
    def generate_what_changed(self, tx_info: TransactionInfo) -> List[str]:
        """Generate bullet points of what changed"""
        changes = []
        
        if tx_info.status == 'failed':
            fee_formatted = self.format_amount(tx_info.fee_eth)
            changes.append(f"Transaction was reverted — no funds were transferred")
            changes.append(f"You paid {fee_formatted} ETH in gas fees (fees are charged even when transactions fail)")
            return changes
        
        if tx_info.value_eth > 0:
            eth_amount = self.format_amount(tx_info.value_eth)
            receiver_short = self.format_address(tx_info.receiver)
            changes.append(f"Your ETH balance decreased by {eth_amount} ETH")
            changes.append(f"Recipient {receiver_short} received {eth_amount} ETH")
        
        if tx_info.tokens_sent:
            for token in tx_info.tokens_sent:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                changes.append(f"Your {token['symbol']} balance decreased by {formatted_amount}")
        
        if tx_info.tokens_received:
            for token in tx_info.tokens_received:
                amount = Decimal(token['amount']) / Decimal(10 ** token['decimals'])
                formatted_amount = self.format_amount(amount, token['decimals'])
                changes.append(f"Your {token['symbol']} balance increased by {formatted_amount}")
        
        fee_formatted = self.format_amount(tx_info.fee_eth)
        changes.append(f"Gas fees of {fee_formatted} ETH were deducted from your balance")
        
        if tx_info.contract_interactions:
            changes.append(f"Interacted with {len(tx_info.contract_interactions)} smart contract(s)")
        
        return changes
    
    def generate_why_this_happened(self, tx_info: TransactionInfo) -> str:
        """Generate explanation of why transaction behaved this way"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        if tx_info.status == 'failed':
            return f"This transaction on {chain_name} was reverted, which means the blockchain rejected it before any changes could occur. This typically happens when a smart contract encounters an error, runs out of gas, or encounters a condition that prevents completion. Your funds remain unchanged, but the gas fee was still charged because the network processed your request."
        
        if tx_info.value_eth > 0 and not tx_info.tokens_sent and not tx_info.tokens_received:
            return f"You initiated a simple ETH transfer on {chain_name}. The blockchain processed your request, moved the funds from your address to the recipient, and deducted the gas fee from your balance. This is a standard transfer operation."
        
        if tx_info.tokens_sent or tx_info.tokens_received:
            return f"You executed a token transfer on {chain_name}. The blockchain updated the token balances accordingly, moving tokens between addresses as specified. Gas fees were charged to cover the network processing cost."
        
        if tx_info.contract_interactions:
            return f"You interacted with a smart contract on {chain_name}. The contract executed its programmed logic, which may have involved multiple operations like swaps, approvals, or other DeFi actions. The gas fee reflects the computational work required to process these operations."
        
        return f"Your transaction on {chain_name} was processed successfully. The blockchain executed the requested operations and updated the necessary balances and states."
    
    def generate_should_you_worry(self, tx_info: TransactionInfo) -> Dict[str, str]:
        """Generate risk assessment"""
        if tx_info.status == 'failed':
            return {
                "risk_level": "low",
                "explanation": "There's no need to worry. Failed transactions are common and don't indicate a security issue. Your funds are safe — nothing was transferred. The only cost was the gas fee, which is normal. If this was intentional, you may want to check why it failed (insufficient gas, contract error, etc.) and try again if needed."
            }
        
        # Check for suspicious patterns
        risk_level = "low"
        explanation = "Everything looks normal. Your transaction completed as expected, and the changes match what you intended. Your funds are secure."
        
        # High gas fees might be medium risk
        if tx_info.fee_eth > Decimal('0.1'):  # More than 0.1 ETH in fees
            risk_level = "medium"
            explanation = "Your transaction completed successfully, but the gas fees were higher than typical. This is usually due to network congestion or complex contract interactions. Your funds are safe, but you may want to monitor gas prices for future transactions."
        
        # Multiple contract interactions might need attention
        if len(tx_info.contract_interactions) > 3:
            risk_level = "medium"
            explanation = "Your transaction involved multiple contract interactions, which is normal for complex DeFi operations. Everything completed successfully. If you didn't expect this complexity, review the transaction details to ensure it matches your intentions."
        
        return {
            "risk_level": risk_level,
            "explanation": explanation
        }
    
    def generate_next_steps(self, tx_info: TransactionInfo) -> List[str]:
        """Generate recommended next steps"""
        steps = []
        
        if tx_info.status == 'failed':
            steps.append("Review why the transaction failed — check if you had sufficient gas or if there was a contract error")
            steps.append("If this was intentional, you can try again with adjusted parameters")
            steps.append("Save this transaction hash for your records")
        else:
            steps.append("Verify the transaction details match what you intended")
            steps.append("Save this transaction hash for your records")
            
            if tx_info.contract_interactions:
                steps.append("If you interacted with a contract, verify the contract address is legitimate")
        
        return steps
    
    def rewrite_response(self, tx_info: TransactionInfo) -> Dict:
        """Main function to rewrite transaction data into human-friendly response"""
        chain_name = self.CHAIN_DISPLAY_NAMES.get(tx_info.chain, tx_info.chain.capitalize())
        
        return {
            "headline": self.generate_headline(tx_info),
            "chain": chain_name,
            "status": tx_info.status,
            "one_line_summary": self.generate_one_line_summary(tx_info),
            "what_changed": self.generate_what_changed(tx_info),
            "why_this_happened": self.generate_why_this_happened(tx_info),
            "should_you_worry": self.generate_should_you_worry(tx_info),
            "next_steps": self.generate_next_steps(tx_info)
        }
