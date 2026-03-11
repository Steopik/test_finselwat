from pydantic import BaseModel


class AcceptGuaranteeMessage(BaseModel):
    Name: str
    BankGuaranteeHash: str
    Sign: str
    SignerCert: str