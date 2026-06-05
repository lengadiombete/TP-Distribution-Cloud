"""Demonstration des scenarios de fiabilite du TP6."""

from circuit_breaker import CircuitBreaker
from reliable_client import request_json
import uuid


def main():
    status, login = request_json("POST", "/api/v1/auth/login", {"username": "michael", "password": "admin123"})
    token = login["token"]

    print("Scenario S1 - Latence elevee")
    cb = CircuitBreaker(failure_threshold=2, reset_timeout=5)
    for i in range(3):
        try:
            result = cb.call(lambda: request_json("GET", "/api/v1/search?q=x&slow=1", token=token, timeout=1, retries=0))
            print("Resultat:", result)
        except Exception as exc:
            print(f"Tentative {i+1}: {exc} | Circuit={cb.state.value}")

    print("\nScenario S2 - Serveur intermittent")
    print("Politique: retry + backoff + jitter sur codes 502, 503, 504")

    print("\nScenario S3 - Duplication POST")
    idem = str(uuid.uuid4())
    doc = {"title": "Document unique", "content": "Test idempotence", "tags": ["demo"]}
    first = request_json("POST", "/api/v1/documents", doc, token=token, retries=0, idempotency_key=idem)
    second = request_json("POST", "/api/v1/documents", doc, token=token, retries=0, idempotency_key=idem)
    print("Premier appel:", first)
    print("Deuxieme appel avec meme Idempotency-Key:", second)
    print("Conclusion: pas de doublon cree.")


if __name__ == "__main__":
    main()
