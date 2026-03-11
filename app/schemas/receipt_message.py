from pydantic import BaseModel


class ReceiptMessage(BaseModel):
    BankGuaranteeHash: str