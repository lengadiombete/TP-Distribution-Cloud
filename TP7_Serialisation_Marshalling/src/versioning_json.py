"""TP7.2 - Versioning JSON : lecteur v2 compatible v1."""

from document_contract import deserialize_document, serialize_document, Document


def deserialize_document_v2(raw: str | bytes) -> Document:
    """
    Lecteur v2 : accepte v1 et v2.
    Stratégie choisie : tolérer les champs inconnus pour compatibilité avant,
    mais ne jamais les stocker ni les réémettre.
    """
    return deserialize_document(raw, allow_unknown=True)


if __name__ == "__main__":
    payload_v1 = '{"id":1,"title":"X","author":"A"}'
    payload_v2 = '{"id":1,"title":"X","author":"A","tags":["tp"],"classification":"public"}'
    payload_v2_unknown = '{"id":1,"title":"X","author":"A","classification":"public","priority":"urgent"}'
    payload_bad = '{"id":1,"title":"X","author":"A","classification":"top_secret"}'

    for raw in [payload_v1, payload_v2, payload_v2_unknown, payload_bad]:
        try:
            doc = deserialize_document_v2(raw)
            print("ACCEPTE:", doc)
            print("Réémission propre:", serialize_document(doc))
        except ValueError as exc:
            print("REJETE:", exc)
