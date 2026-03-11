import json
from datetime import datetime, timezone
from uuid import UUID

from app.schemas.transaction import Transaction
from app.schemas.message import Message
from app.schemas.receipt_message import ReceiptMessage

from app.utils.base64_utils import encode_json_string
from app.utils.hash_utils import calculate_transaction_hash
from app.utils.signature_utils import generate_signature


def create_receipt(bank_guarantee_hash: str, chain_guid: UUID):
    receipt = ReceiptMessage(
        BankGuaranteeHash=bank_guarantee_hash
    )

    receipt_json = json.dumps(receipt.dict(), default=str, ensure_ascii=False)

    message = Message(
        Data=encode_json_string(receipt_json),
        SenderBranch="SYSTEM_B",
        ReceiverBranch="SYSTEM_A",
        InfoMessageType=215,
        MessageTime=datetime.now(timezone.utc),
        ChainGuid=chain_guid,
        PreviousTransactionHash=None,
        Metadata=None
    )

    message_json = json.dumps(message.dict(), default=str, ensure_ascii=False)

    encoded_message = encode_json_string(message_json)

    transaction_dict = {
        "TransactionType": 9,
        "Data": encoded_message,
        "Hash": "",
        "Sign": "",
        "SignerCert": "",
        "TransactionTime": datetime.now(timezone.utc),
        "Metadata": None,
        "TransactionIn": None,
        "TransactionOut": None
    }

    hash_value = calculate_transaction_hash(transaction_dict)

    sign = generate_signature(hash_value)

    transaction = Transaction(
        TransactionType=9,
        Data=encoded_message,
        Hash=hash_value,
        Sign=sign,
        SignerCert=encode_json_string("SYSTEM_B"),
        TransactionTime=datetime.now(timezone.utc),
        Metadata=None,
        TransactionIn=None,
        TransactionOut=None
    )

    return transaction