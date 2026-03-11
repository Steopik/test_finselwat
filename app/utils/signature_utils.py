import base64


def generate_signature(hash_value: str) -> str:
    """Эмуляция ЭЦП"""
    hash_bytes = bytes.fromhex(hash_value)
    return base64.b64encode(hash_bytes).decode("utf-8")


def verify_signature(hash_value: str, signature: str) -> bool:
    expected_signature = generate_signature(hash_value)
    return expected_signature == signature