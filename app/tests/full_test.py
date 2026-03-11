import json
import base64
import hashlib
import requests
from datetime import datetime, timezone
from uuid import uuid4

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"


def encode_b64(data: str) -> str:
    return base64.b64encode(data.encode("utf-8")).decode("utf-8")


def decode_b64(data: str) -> str:
    return base64.b64decode(data).decode("utf-8")


def calc_transaction_hash(tx_dict: dict) -> str:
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


def gen_signature(hash_value: str) -> str:
    return base64.b64encode(bytes.fromhex(hash_value)).decode("utf-8")


def calc_signed_api_data_hash(data_string: str) -> str:
    return hashlib.sha256(data_string.encode("utf-8")).hexdigest().upper()


def print_result(test_name: str, passed: bool, details: str = ""):
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"{status} | {test_name}")
    if details and not passed:
        print(f"       {YELLOW}→ {details}{RESET}")


def test_health():
    try:
        resp = requests.get(f"{BASE_URL}/api/health", timeout=5)
        passed = resp.status_code == 200 and resp.text.strip() == '"OK"'
        print_result("Health Check", passed, f"Status: {resp.status_code}, Body: {resp.text}")
        return passed
    except Exception as e:
        print_result("Health Check", False, str(e))
        return False


def test_outgoing_with_data():
    try:
        search_request = {
            "StartDate": "2024-01-01T00:00:00+00:00",
            "EndDate": "2025-12-31T23:59:59+00:00",
            "Limit": 10,
            "Offset": 0
        }
        data_b64 = encode_b64(json.dumps(search_request))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/outgoing", json=request, timeout=5)
        
        if resp.status_code != 200:
            print_result("Outgoing (with data)", False, f"Status: {resp.status_code}")
            return False
        
        response_data = resp.json()
        decoded = json.loads(decode_b64(response_data["Data"]))
        
        passed = decoded.get("Count", 0) >= 1
        print_result("Outgoing (with data)", passed, f"Count: {decoded.get('Count', 0)}")
        return passed
    except Exception as e:
        print_result("Outgoing (with data)", False, str(e))
        return False


def test_outgoing_empty_period():
    try:
        search_request = {
            "StartDate": "2020-01-01T00:00:00+00:00",
            "EndDate": "2020-12-31T23:59:59+00:00",
            "Limit": 10,
            "Offset": 0
        }
        data_b64 = encode_b64(json.dumps(search_request))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/outgoing", json=request, timeout=5)
        
        if resp.status_code != 200:
            print_result("Outgoing (empty period)", False, f"Status: {resp.status_code}")
            return False
        
        response_data = resp.json()
        decoded = json.loads(decode_b64(response_data["Data"]))
        
        passed = decoded.get("Count", 0) == 0
        print_result("Outgoing (empty period)", passed, f"Count: {decoded.get('Count', 0)}")
        return passed
    except Exception as e:
        print_result("Outgoing (empty period)", False, str(e))
        return False


def test_incoming_empty_array():
    try:
        transactions_data = {"Transactions": [], "Count": 0}
        data_b64 = encode_b64(json.dumps(transactions_data))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request, timeout=5)
        
        passed = resp.status_code == 200
        print_result("Incoming (empty array)", passed, f"Status: {resp.status_code}")
        return passed
    except Exception as e:
        print_result("Incoming (empty array)", False, str(e))
        return False


def test_incoming_invalid_base64():
    try:
        request = {
            "Data": "NOT_VALID_BASE64!!!",
            "Sign": "dGVzdA==",
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request, timeout=5)
        
        passed = resp.status_code == 400
        print_result("Incoming (invalid Base64)", passed, f"Status: {resp.status_code}")
        return passed
    except Exception as e:
        print_result("Incoming (invalid Base64)", False, str(e))
        return False


def test_incoming_invalid_hash():
    try:
        inner_message = {
            "BankGuaranteeHash": "TEST_HASH_123"
        }
        
        message = {
            "Data": encode_b64(json.dumps(inner_message)),
            "SenderBranch": "SYSTEM_A",
            "ReceiverBranch": "SYSTEM_B",
            "InfoMessageType": 202,
            "MessageTime": datetime.now(timezone.utc).isoformat(),
            "ChainGuid": str(uuid4()),
            "PreviousTransactionHash": None,
            "Metadata": None
        }
        
        tx = {
            "TransactionType": 9,
            "Data": encode_b64(json.dumps(message)),
            "Hash": "0000000000000000000000000000000000000000000000000000000000000000",
            "Sign": gen_signature("0000000000000000000000000000000000000000000000000000000000000000"),
            "SignerCert": encode_b64("SYSTEM_A"),
            "TransactionTime": datetime.now(timezone.utc).isoformat(),
            "Metadata": None,
            "TransactionIn": None,
            "TransactionOut": None
        }
        
        transactions_data = {"Transactions": [tx], "Count": 1}
        data_b64 = encode_b64(json.dumps(transactions_data))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request, timeout=5)
        
        passed = resp.status_code == 400
        print_result("Incoming (invalid hash)", passed, f"Status: {resp.status_code}")
        return passed
    except Exception as e:
        print_result("Incoming (invalid hash)", False, str(e))
        return False


def test_incoming_valid_transaction():
    try:
        inner_message = {
            "BankGuaranteeHash": "5D6F8E2A1C3B9F4D7E8A2C5B1D3F6E8A9C2D4F6A8B1C3E5F7A9D2B4C6E8F0A1"
        }
        
        message = {
            "Data": encode_b64(json.dumps(inner_message)),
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
        
        hash_value = calc_transaction_hash(tx_dict)
        sign = gen_signature(hash_value)
        
        tx_dict["Hash"] = hash_value
        tx_dict["Sign"] = sign
        
        transactions_data = {"Transactions": [tx_dict], "Count": 1}
        data_b64 = encode_b64(json.dumps(transactions_data))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request, timeout=5)
        
        if resp.status_code != 200:
            print_result("Incoming (valid transaction)", False, f"Status: {resp.status_code}")
            return False
        
        response_data = resp.json()
        decoded = json.loads(decode_b64(response_data["Data"]))
        
        passed = decoded.get("Count", 0) >= 1
        print_result("Incoming (valid transaction)", passed, f"Receipts: {decoded.get('Count', 0)}")
        return passed
    except Exception as e:
        print_result("Incoming (valid transaction)", False, str(e))
        return False


def test_incoming_receipt_type_215():
    try:
        receipt_message = {
            "BankGuaranteeHash": "TEST_HASH"
        }
        
        message = {
            "Data": encode_b64(json.dumps(receipt_message)),
            "SenderBranch": "SYSTEM_A",
            "ReceiverBranch": "SYSTEM_B",
            "InfoMessageType": 215,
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
        
        hash_value = calc_transaction_hash(tx_dict)
        sign = gen_signature(hash_value)
        
        tx_dict["Hash"] = hash_value
        tx_dict["Sign"] = sign
        
        transactions_data = {"Transactions": [tx_dict], "Count": 1}
        data_b64 = encode_b64(json.dumps(transactions_data))
        
        request = {
            "Data": data_b64,
            "Sign": gen_signature(calc_signed_api_data_hash(data_b64)),
            "SignerCert": encode_b64("SYSTEM_A")
        }
        
        resp = requests.post(f"{BASE_URL}/api/messages/incoming", json=request, timeout=5)
        
        if resp.status_code != 200:
            print_result("Incoming (receipt 215 - no receipt generated)", False, f"Status: {resp.status_code}")
            return False
        
        response_data = resp.json()
        decoded = json.loads(decode_b64(response_data["Data"]))
        
        passed = decoded.get("Count", 0) == 0
        print_result("Incoming (receipt 215 - no receipt generated)", passed, f"Receipts: {decoded.get('Count', 0)}")
        return passed
    except Exception as e:
        print_result("Incoming (receipt 215 - no receipt generated)", False, str(e))
        return False


def main():
    print("=" * 70)
    print("API Testing - Finselwat Test Assignment")
    print("=" * 70)
    print()
    
    results = []
    
    results.append(test_health())
    results.append(test_outgoing_with_data())
    results.append(test_outgoing_empty_period())
    results.append(test_incoming_empty_array())
    results.append(test_incoming_invalid_base64())
    results.append(test_incoming_invalid_hash())
    results.append(test_incoming_valid_transaction())
    results.append(test_incoming_receipt_type_215())
    
    print()
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 70)
    
    return all(results)


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)