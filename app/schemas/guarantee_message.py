from pydantic import BaseModel
from datetime import datetime
from typing import List
from decimal import Decimal
from .obligation import Obligation


class GuaranteeMessage(BaseModel):
    InformationType: int
    InformationTypeString: str
    Number: str
    IssuedDate: datetime

    Guarantor: str
    Beneficiary: str
    Principal: str

    Obligations: List[Obligation]

    StartDate: datetime
    EndDate: datetime

    CurrencyCode: str
    CurrencyName: str

    Amount: Decimal

    RevokationInfo: str
    ClaimRightTransfer: str
    PaymentPeriod: str

    SignerName: str
    AuthorizedPosition: str

    BankGuaranteeHash: str