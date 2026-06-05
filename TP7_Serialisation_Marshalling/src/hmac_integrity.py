"""Lab sécurité - Signature HMAC pour vérifier l'intégrité d'un payload."""

import hashlib
import hmac
import json

SECRET_KEY = b"cle_partagee_entre_services"


def sign_payload(data: dict) -> tuple[str, str]:
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    sig = hmac.new(SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return payload, sig


def verify_payload(payload_json: str, received_sig: str) -> bool:
    expected = hmac.new(SECRET_KEY, payload_json.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received_sig)


if __name__ == "__main__":
    payload, signature = sign_payload({"id": 1, "title": "Document sûr"})
    print("Payload:", payload)
    print("Signature:", signature)
    print("Vérification OK:", verify_payload(payload, signature))
    print("Vérification après modification:", verify_payload(payload.replace("1", "2"), signature))
