"""
TP7.3 - Démonstration Protobuf.
Préparation :
  pip install protobuf grpcio-tools
  python -m grpc_tools.protoc -I. --python_out=. document.proto
Puis lancer :
  python protobuf_demo.py
"""

import json


def main() -> None:
    try:
        import document_pb2  # généré depuis document.proto
    except ImportError:
        print("document_pb2.py absent.")
        print("Commande à exécuter dans ce dossier :")
        print("python -m grpc_tools.protoc -I. --python_out=. document.proto")
        return

    doc = document_pb2.Document(
        id=42,
        title="Rapport Q1",
        author="Michael Lengadio",
        tags=["json", "protobuf", "tp7"],
        classification="confidential",
        priority="normal",
    )

    pb_bytes = doc.SerializeToString()
    decoded = document_pb2.Document()
    decoded.ParseFromString(pb_bytes)

    json_payload = {
        "id": 42,
        "title": "Rapport Q1",
        "author": "Michael Lengadio",
        "tags": ["json", "protobuf", "tp7"],
        "classification": "confidential",
        "priority": "normal",
    }
    json_bytes = json.dumps(json_payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    print("Document décodé Protobuf:", decoded)
    print("Taille JSON:", len(json_bytes), "octets")
    print("Taille Protobuf:", len(pb_bytes), "octets")
    print("Ratio JSON/Protobuf:", round(len(json_bytes) / len(pb_bytes), 2))


if __name__ == "__main__":
    main()
