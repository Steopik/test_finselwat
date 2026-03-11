import json
from datetime import datetime, timezone
from uuid import uuid4

from app.schemas.transaction import Transaction
from app.schemas.message import Message
from app.schemas.guarantee_message import GuaranteeMessage
from app.schemas.obligation import Obligation
from app.schemas.tax import Tax

from app.repository.storage import transaction_repository

from app.utils.base64_utils import encode_json_string
from app.utils.hash_utils import calculate_transaction_hash
from app.utils.signature_utils import generate_signature


def create_initial_transaction():

    tax1 = Tax(
        Number="1",
        NameTax="Обязательство по контракту №К-2024-01",
        Amount=50000.00,
        PennyAmount=0.00
    )

    tax2 = Tax(
        Number="2",
        NameTax="Гарантийное обеспечение",
        Amount=15000.00,
        PennyAmount=500.00
    )

    obligation = Obligation(
        Type=1,
        StartDate=datetime(2024, 6, 1, 0, 0, 0, tzinfo=timezone.utc),
        EndDate=datetime(2024, 12, 1, 0, 0, 0, tzinfo=timezone.utc),
        ActDate=datetime(2024, 5, 15, 0, 0, 0, tzinfo=timezone.utc),
        ActNumber="ПР-2024/05/15-001",
        Taxs=[tax1, tax2]
    )

    guarantee = GuaranteeMessage(
        InformationType=201,
        InformationTypeString="Выдача гарантии",
        Number="BG-2024-001",
        IssuedDate=datetime(2024, 5, 20, 10, 0, 0, tzinfo=timezone.utc),
        Guarantor="ООО 'Финансовая гарантия'",
        Beneficiary="Государственное учреждение 'Получатель'",
        Principal="ООО 'Должник'",
        Obligations=[obligation],
        StartDate=datetime(2024, 6, 1, 0, 0, 0, tzinfo=timezone.utc),
        EndDate=datetime(2024, 12, 15, 0, 0, 0, tzinfo=timezone.utc),
        CurrencyCode="USD",
        CurrencyName="Доллар США",
        Amount=65000.00,
        RevokationInfo="Безотзывная",
        ClaimRightTransfer="Не допускается",
        PaymentPeriod="5 рабочих дней с момента получения требования",
        SignerName="Иванов Иван Иванович",
        AuthorizedPosition="Генеральный директор",
        BankGuaranteeHash="5D6F8E2A1C3B9F4D7E8A2C5B1D3F6E8A9C2D4F6A8B1C3E5F7A9D2B4C6E8F0A1"
    )

    guarantee_json = json.dumps(guarantee.dict(), default=str, ensure_ascii=False)

    message = Message(
        Data=encode_json_string(guarantee_json),
        SenderBranch="SYSTEM_B",
        ReceiverBranch="SYSTEM_A",
        InfoMessageType=201,
        MessageTime=datetime(2024, 5, 20, 10, 0, 0, tzinfo=timezone.utc),
        ChainGuid=uuid4(),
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
        "TransactionTime": datetime(2024, 5, 20, 10, 0, 0, tzinfo=timezone.utc),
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
        TransactionTime=datetime(2024, 5, 20, 10, 0, 0, tzinfo=timezone.utc),
        Metadata=None,
        TransactionIn=None,
        TransactionOut=None
    )

    transaction_repository.save(transaction)