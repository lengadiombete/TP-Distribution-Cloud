"""
TP7.1 - Contrat JSON + validation stricte
Séance 7 : Sérialisation et Marshalling
"""

from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

ALLOWED_CLASSIFICATIONS = {"public", "internal", "confidential", "secret"}
ALLOWED_ROLES = {"viewer", "editor", "admin"}
MAX_PAYLOAD_SIZE = 1_000_000
ISO_Z_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")


@dataclass
class Document:
    id: int
    title: str
    author: str
    tags: list[str] = field(default_factory=list)
    classification: str = "internal"
    created_at: str | None = None
    # Champ sensible : il ne doit jamais être sérialisé vers l'extérieur.
    internal_notes: str | None = field(default=None, repr=False)


@dataclass
class UserPublic:
    username: str
    display_name: str
    role: str
    # Champ sensible volontairement exclu de la sérialisation.
    password_hash: str | None = field(default=None, repr=False)


class ValidationError(ValueError):
    """Erreur interne de validation. Le client reçoit un message générique."""


def _require_dict(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValidationError("La racine du payload doit être un objet JSON")
    return data


def _parse_json(raw: str | bytes) -> dict[str, Any]:
    if isinstance(raw, bytes) and len(raw) > MAX_PAYLOAD_SIZE:
        raise ValidationError("Payload trop grand")
    if isinstance(raw, str) and len(raw.encode("utf-8")) > MAX_PAYLOAD_SIZE:
        raise ValidationError("Payload trop grand")
    try:
        return _require_dict(json.loads(raw))
    except json.JSONDecodeError as exc:
        logger.warning("JSON invalide: %s", exc)
        raise ValidationError("Payload JSON invalide") from exc


def validate_document(data: dict[str, Any], *, allow_unknown: bool = False) -> Document:
    allowed = {"id", "title", "author", "tags", "classification", "created_at"}
    required = {"id", "title", "author"}

    if not allow_unknown:
        unknown = set(data) - allowed
        if unknown:
            raise ValidationError(f"Champs inconnus interdits: {sorted(unknown)}")

    missing = required - set(data)
    if missing:
        raise ValidationError(f"Champs obligatoires manquants: {sorted(missing)}")

    doc_id = data["id"]
    if not isinstance(doc_id, int) or isinstance(doc_id, bool) or doc_id <= 0:
        raise ValidationError("id doit être un entier positif")

    title = data["title"]
    if not isinstance(title, str) or not (1 <= len(title.strip()) <= 200):
        raise ValidationError("title doit être une chaîne non vide de 1 à 200 caractères")

    author = data["author"]
    if not isinstance(author, str) or not (1 <= len(author.strip()) <= 100):
        raise ValidationError("author doit être une chaîne de 1 à 100 caractères")

    tags = data.get("tags", [])
    if not isinstance(tags, list) or len(tags) > 20:
        raise ValidationError("tags doit être une liste de 0 à 20 éléments")
    if not all(isinstance(t, str) and 1 <= len(t.strip()) <= 50 for t in tags):
        raise ValidationError("chaque tag doit être une chaîne de 1 à 50 caractères")

    classification = data.get("classification", "internal")
    if not isinstance(classification, str) or classification not in ALLOWED_CLASSIFICATIONS:
        raise ValidationError("classification hors allowlist")

    created_at = data.get("created_at")
    if created_at is not None:
        if not isinstance(created_at, str) or not ISO_Z_RE.match(created_at):
            raise ValidationError("created_at doit respecter YYYY-MM-DDTHH:MM:SSZ")
        try:
            datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError as exc:
            raise ValidationError("created_at n'est pas une date valide") from exc

    return Document(
        id=doc_id,
        title=title.strip(),
        author=author.strip(),
        tags=[t.strip() for t in tags],
        classification=classification,
        created_at=created_at,
    )


def serialize_document(doc: Document) -> str:
    data = asdict(doc)
    data.pop("internal_notes", None)
    data = {k: v for k, v in data.items() if v is not None}
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def deserialize_document(raw: str | bytes, *, allow_unknown: bool = False) -> Document:
    try:
        return validate_document(_parse_json(raw), allow_unknown=allow_unknown)
    except ValidationError as exc:
        logger.warning("Validation document échouée: %s", exc)
        raise ValueError("Payload document invalide") from exc


def validate_user_public(data: dict[str, Any]) -> UserPublic:
    allowed = {"username", "display_name", "role"}
    required = allowed
    unknown = set(data) - allowed
    if unknown:
        raise ValidationError(f"Champs inconnus interdits: {sorted(unknown)}")
    missing = required - set(data)
    if missing:
        raise ValidationError(f"Champs obligatoires manquants: {sorted(missing)}")

    username = data["username"]
    display_name = data["display_name"]
    role = data["role"]

    if not isinstance(username, str) or not USERNAME_RE.match(username):
        raise ValidationError("username invalide")
    if not isinstance(display_name, str) or not (1 <= len(display_name.strip()) <= 100):
        raise ValidationError("display_name invalide")
    if not isinstance(role, str) or role not in ALLOWED_ROLES:
        raise ValidationError("role hors allowlist")

    return UserPublic(username=username, display_name=display_name.strip(), role=role)


def serialize_user_public(user: UserPublic) -> str:
    data = asdict(user)
    data.pop("password_hash", None)
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def deserialize_user_public(raw: str | bytes) -> UserPublic:
    try:
        return validate_user_public(_parse_json(raw))
    except ValidationError as exc:
        logger.warning("Validation utilisateur échouée: %s", exc)
        raise ValueError("Payload utilisateur invalide") from exc


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

    tests = [
        ("Document valide", '{"id":1,"title":"Rapport Q1","author":"Alice","tags":["finance"],"classification":"confidential"}', True),
        ("Document valide v1", '{"id":2,"title":"Note","author":"Michael"}', True),
        ("Champ manquant", '{"id":3,"title":"X"}', False),
        ("Type erroné", '{"id":"3","title":"X","author":"A"}', False),
        ("Classification invalide", '{"id":3,"title":"X","author":"A","classification":"top_secret"}', False),
    ]

    for name, raw, should_pass in tests:
        try:
            doc = deserialize_document(raw)
            print(f"[OK] {name}: {doc}")
            assert should_pass
        except ValueError as exc:
            print(f"[REJET] {name}: {exc}")
            assert not should_pass

    user = UserPublic("alice_d", "Alice Dupont", "editor", password_hash="SECRET")
    print("Utilisateur sérialisé sans mot de passe:", serialize_user_public(user))
