import json
from fastapi import HTTPException

from app.schemas.search import SearchRequest
from app.schemas.transactions_data import TransactionsData
from app.schemas.message import Message

from app.repository.storage import transaction_repository

from app.utils.base64_utils import decode_json_string
from app.utils.hash_utils import calculate_transaction_hash

from app.services.receipt_service import create_receipt


class MessageService:

    def get_outgoing(self, search: SearchRequest):

        transactions, count = transaction_repository.find_outgoing_messages(
            receiver="SYSTEM_A",
            start_date=search.StartDate,
            end_date=search.EndDate,
            limit=search.Limit,
            offset=search.Offset
        )

        return TransactionsData(
            Transactions=transactions,
            Count=count
        )


    def process_incoming(self, transactions_data: TransactionsData):

        receipts = []

        for tx in transactions_data.Transactions:

            tx_dict = tx.model_dump()

            recalculated_hash = calculate_transaction_hash(tx_dict)

            if recalculated_hash != tx.Hash:
                raise HTTPException(
                    status_code=400,
                    detail=f"Hash mismatch. Expected: {tx.Hash}, Calculated: {recalculated_hash}"
                )

            if not tx.Sign:
                raise HTTPException(status_code=400, detail="Empty signature in transaction")

            transaction_repository.save(tx)

            message_json = decode_json_string(tx.Data)

            message_dict = json.loads(message_json)

            message = Message(**message_dict)

            if message.InfoMessageType != 215:

                inner_json = decode_json_string(message.Data)

                inner_dict = json.loads(inner_json)

                bank_hash = inner_dict.get("BankGuaranteeHash")

                receipt = create_receipt(
                    bank_guarantee_hash=bank_hash,
                    chain_guid=message.ChainGuid
                )

                receipts.append(receipt)

                transaction_repository.save(receipt)

        return TransactionsData(
            Transactions=receipts,
            Count=len(receipts)
        )


message_service = MessageService()