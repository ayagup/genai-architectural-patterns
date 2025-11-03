"""
Pattern 190: Compensation Pattern
Purpose: Undo actions when transaction fails
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class TransactionStatus(Enum):
    """Transaction status."""
    PENDING = "pending"
    COMMITTED = "committed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"
    FAILED = "failed"


@dataclass
class Action:
    """Action with compensation."""
    name: str
    execute: Callable
    compensate: Callable
    executed: bool = False
    compensated: bool = False


@dataclass
class Transaction:
    """Transaction record."""
    id: str
    actions: List[Action]
    status: TransactionStatus = TransactionStatus.PENDING
    timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


class CompensationPattern:
    """
    Compensation Pattern - Undo actions when transaction fails.
    
    Features:
    - Transaction management
    - Automatic compensation
    - Rollback on failure
    - Compensation history
    - Saga pattern support
    """
    
    def __init__(self):
        self.transactions: Dict[str, Transaction] = {}
        self.stats = {
            "total_transactions": 0,
            "committed": 0,
            "compensated": 0,
            "failed": 0
        }
    
    def execute_transaction(self, transaction: Transaction) -> bool:
        """Execute transaction with compensation on failure."""
        self.stats["total_transactions"] += 1
        transaction.status = TransactionStatus.PENDING
        executed_actions = []
        
        try:
            # Execute all actions
            for action in transaction.actions:
                print(f"  Executing: {action.name}")
                action.execute()
                action.executed = True
                executed_actions.append(action)
            
            # All succeeded - commit
            transaction.status = TransactionStatus.COMMITTED
            self.stats["committed"] += 1
            self.transactions[transaction.id] = transaction
            print(f"✅ Transaction {transaction.id} committed")
            return True
            
        except Exception as e:
            # Failure - compensate executed actions in reverse
            print(f"❌ Transaction {transaction.id} failed: {e}")
            transaction.error = str(e)
            transaction.status = TransactionStatus.COMPENSATING
            
            print(f"⚠️  Compensating {len(executed_actions)} actions...")
            for action in reversed(executed_actions):
                try:
                    print(f"  Compensating: {action.name}")
                    action.compensate()
                    action.compensated = True
                except Exception as comp_error:
                    print(f"  ⚠️  Compensation failed for {action.name}: {comp_error}")
            
            transaction.status = TransactionStatus.COMPENSATED
            self.stats["compensated"] += 1
            self.transactions[transaction.id] = transaction
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get transaction statistics."""
        success_rate = (
            self.stats["committed"] / self.stats["total_transactions"] * 100
            if self.stats["total_transactions"] > 0 else 0
        )
        
        return {
            **self.stats,
            "success_rate": f"{success_rate:.1f}%"
        }


if __name__ == "__main__":
    print("=== Compensation Pattern Demo ===\n")
    
    pattern = CompensationPattern()
    
    # Define actions with compensation
    db_data = {"balance": 1000}
    
    def debit_account():
        print(f"    Debiting account (balance: {db_data['balance']})")
        db_data['balance'] -= 100
    
    def compensate_debit():
        print(f"    Reversing debit (balance: {db_data['balance']})")
        db_data['balance'] += 100
    
    def send_payment():
        print(f"    Sending payment")
        # Simulate payment
        pass
    
    def compensate_payment():
        print(f"    Reversing payment")
        pass
    
    def send_notification():
        print(f"    Sending notification")
        raise Exception("Notification service unavailable")  # Simulate failure
    
    def compensate_notification():
        print(f"    No notification to reverse")
        pass
    
    # Create transaction
    transaction = Transaction(
        id="TXN-001",
        actions=[
            Action("debit_account", debit_account, compensate_debit),
            Action("send_payment", send_payment, compensate_payment),
            Action("send_notification", send_notification, compensate_notification)
        ]
    )
    
    print("1. Executing transaction with compensation:\n")
    print(f"Initial balance: ${db_data['balance']}")
    success = pattern.execute_transaction(transaction)
    print(f"\nFinal balance: ${db_data['balance']}")
    print(f"Success: {success}\n")
    
    # Successful transaction
    print("\n2. Successful transaction:\n")
    db_data['balance'] = 1000
    
    transaction2 = Transaction(
        id="TXN-002",
        actions=[
            Action("debit_account", debit_account, compensate_debit),
            Action("send_payment", send_payment, compensate_payment)
        ]
    )
    
    print(f"Initial balance: ${db_data['balance']}")
    success = pattern.execute_transaction(transaction2)
    print(f"\nFinal balance: ${db_data['balance']}")
    print(f"Success: {success}\n")
    
    print("\n=== Statistics ===")
    stats = pattern.get_stats()
    print(f"Total transactions: {stats['total_transactions']}")
    print(f"Committed: {stats['committed']}")
    print(f"Compensated: {stats['compensated']}")
    print(f"Success rate: {stats['success_rate']}")
