import base64


def encode_bytes(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")


def decode_to_bytes(data: str) -> bytes:
    return base64.b64decode(data)


def encode_json_string(json_str: str) -> str:
    return encode_bytes(json_str.encode("utf-8"))


def decode_json_string(data: str) -> str:
    return decode_to_bytes(data).decode("utf-8")