from fastapi import APIRouter, HTTPException
import json
import base64

from app.schemas.signed_api_data import SignedApiData
from app.schemas.search import SearchRequest
from app.schemas.transactions_data import TransactionsData

from app.services.message_service import message_service

from app.utils.base64_utils import decode_json_string, encode_json_string
from app.utils.hash_utils import calculate_transaction_hash, calculate_signed_api_data_hash
from app.utils.signature_utils import generate_signature


router = APIRouter()


@router.post("/api/messages/outgoing")
def get_outgoing_messages(request: SignedApiData):
    try:
        decoded = decode_json_string(request.Data)
        search_dict = json.loads(decoded)
        search = SearchRequest(**search_dict)

        result = message_service.get_outgoing(search)

        json_data = json.dumps(result.model_dump(), default=str, ensure_ascii=False)
        encoded_data = encode_json_string(json_data)

        response_hash = calculate_signed_api_data_hash(encoded_data)
        response_sign = generate_signature(response_hash)

        return SignedApiData(
            Data=encoded_data,
            Sign=response_sign,
            SignerCert="U1lTVEVNX0I="
        )

    except (base64.binascii.Error, ValueError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid Base64 in Data: {str(e)}")
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON in Data: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/api/messages/incoming")
def send_messages(request: SignedApiData):
    try:
        decoded = decode_json_string(request.Data)
        data_dict = json.loads(decoded)
        transactions_data = TransactionsData(**data_dict)

        result = message_service.process_incoming(transactions_data)

        json_data = json.dumps(result.model_dump(), default=str, ensure_ascii=False)
        encoded_data = encode_json_string(json_data)

        response_hash = calculate_signed_api_data_hash(encoded_data)
        response_sign = generate_signature(response_hash)

        return SignedApiData(
            Data=encoded_data,
            Sign=response_sign,
            SignerCert="U1lTVEVNX0I="
        )

    except (base64.binascii.Error, ValueError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid Base64 in Data: {str(e)}")
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON in Data: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")