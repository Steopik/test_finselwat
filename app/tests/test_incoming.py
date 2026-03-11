import json
import base64
import hashlib
import requests
from datetime import datetime, timezone
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"

def encode_b64(data: str) -> str:
    return base64.b64encode(data.encode("utf-8")).decode("utf-8")

def decode_b64(data: str) -> str:
    return base64.b64decode(data).decode("utf-8")

def calc_hash(tx_dict: dict) -> str:
    tx = tx_dict.copy()
    tx["Hash"] = None
    tx["Sign"] = ""
    json_str = json.dumps(
        tx,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=lambda obj: obj.isoformat() if hasattr(obj, "isoformat") else str(obj)
    )
    return hashlib.sha256(json_str.encode("utf-8")).hexdigest().upper()

def gen_sign(hash_val: str) -> str:
    return base64.b64encode(bytes.fromhex(hash_val)).decode("utf-8")

def create_test_tx():
    inner = {
        "Name": "Test Company",
        "BankGuaranteeHash": "5D6F8E2A1C3B9F4D7E8A2C5B1D3F6E8A9C2D4F6A8B1C3E5F7A9D2B4C6E8F0A1",
        "Sign": "",
        "SignerCert": ""
    }
    
    message = {
        "Data": encode_b64(json.dumps(inner)),
        "SenderBranch": "SYSTEM_A",
        "ReceiverBranch": "SYSTEM_B",
        "InfoMessageType": 202,
        "MessageTime": datetime.now(timezone.utc).isoformat(),
        "ChainGuid": str(uuid4()),
        "PreviousTransactionHash": None,
        "Metadata": None
    }
    
    tx_dict = {
        "TransactionType": 9,
        "Data": encode_b64(json.dumps(message)),
        "Hash": "",
        "Sign": "",
        "SignerCert": encode_b64("SYSTEM_A"),
        "TransactionTime": datetime.now(timezone.utc).isoformat(),
        "Metadata": None,
        "TransactionIn": None,
        "TransactionOut": None
    }
    
    hash_val = calc_hash(tx_dict)
    sign = gen_sign(hash_val)
    
    tx_dict["Hash"] = hash_val
    tx_dict["Sign"] = sign
    
    return tx_dict

def test():
    tx = create_test_tx()
    payload = {"Transactions": [tx], "Count": 1}
    
    data_b64 = encode_b64(json.dumps(payload))
    req_hash = hashlib.sha256(data_b64.encode("utf-8")).hexdigest().upper()
    
    request = {
        "Data": data_b64,
        "Sign": gen_sign(req_hash),
        "SignerCert": encode_b64("SYSTEM_A")
    }
    
    resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request)
    print(f"Status: {resp.status_code}")
    
    if resp.status_code == 200:
        resp_data = resp.json()
        decoded = json.loads(decode_b64(resp_data["Data"]))
        print(f"Receipts count: {decoded['Count']}")
        if decoded["Transactions"]:
            print("Generated receipt:")
            print(json.dumps(decoded["Transactions"][0], indent=2, default=str))
    else:
        print(f"Error: {resp.text}")

if __name__ == "__main__":
    test()