from pydantic import BaseModel


class RejectGuaranteeMessage(BaseModel):
    Name: str
    BankGuaranteeHash: str
    Sign: str
    SignerCert: str
    Reason: str