from typing import List, Tuple
from datetime import datetime

from app.schemas.transaction import Transaction
from app.schemas.message import Message
from app.utils.base64_utils import decode_json_string
import json


class TransactionRepository:
    def __init__(self):
        self.transactions: List[Transaction] = []

    def save(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)

    def save_many(self, transactions: List[Transaction]) -> None:
        self.transactions.extend(transactions)

    def get_all(self) -> List[Transaction]:
        return self.transactions

    def find_outgoing_messages(
        self,
        receiver: str,
        start_date: datetime,
        end_date: datetime,
        limit: int,
        offset: int
    ) -> Tuple[List[Transaction], int]:

        filtered = []

        for tx in self.transactions:

            if not (start_date <= tx.TransactionTime <= end_date):
                continue

            try:
                message_json = decode_json_string(tx.Data)
                message_dict = json.loads(message_json)

                message = Message(**message_dict)

                if message.ReceiverBranch == receiver:
                    filtered.append(tx)

            except Exception:
                continue

        total_count = len(filtered)

        paginated = filtered[offset: offset + limit]

        return paginated, total_count