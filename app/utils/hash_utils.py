import hashlib
import json


def calculate_transaction_hash(transaction_dict: dict) -> str:
    tx = transaction_dict.copy()

    tx["Hash"] = None
    tx["Sign"] = ""

    json_string = json.dumps(
        tx,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=lambda obj: obj.isoformat() if hasattr(obj, "isoformat") else str(obj)
    )

    sha = hashlib.sha256(json_string.encode("utf-8")).hexdigest()

    return sha.upper()


def calculate_signed_api_data_hash(data_string: str) -> str:
    sha = hashlib.sha256(data_string.encode("utf-8")).hexdigest()
    return sha.upper()