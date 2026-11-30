#!/usr/bin/env python3
"""Local authorization and signing-intent PoC; identity is supplied by the lab operator."""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "config" / "authorization-policy.json"


class PolicyError(Exception):
    pass


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_policy() -> dict:
    with POLICY_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def identity_role(policy: dict, actor: str) -> str:
    identity = policy.get("identities", {}).get(actor)
    if not identity or not identity.get("active", False):
        raise PolicyError(f"Identity is unknown or inactive: {actor}")
    return identity["role"]


def has_permission(policy: dict, actor: str, permission: str) -> bool:
    role = identity_role(policy, actor)
    return permission in policy.get("roles", {}).get(role, [])


def delegation_allows(policy: dict, actor: str, permission: str, case_id: str) -> bool:
    now = utc_now()
    for item in policy.get("delegations", []):
        if (item.get("active") and item.get("delegate") == actor
                and item.get("permission") == permission
                and case_id in item.get("case_ids", [])
                and parse_time(item["not_before"]) <= now < parse_time(item["expires_at"])):
            delegator = item.get("delegator")
            if has_permission(policy, delegator, permission):
                return True
    return False


def authorize(policy: dict, actor: str, permission: str, case_id: str,
              workflow_state: str, document_type: str, document_hash: str) -> str:
    identity_role(policy, actor)
    direct = has_permission(policy, actor, permission)
    delegated = delegation_allows(policy, actor, permission, case_id)
    if not direct and not delegated:
        raise PolicyError(f"Permission denied: {actor} cannot {permission}")
    if permission == "document:sign":
        workflow = policy["workflow"]
        if workflow_state != workflow["required_state_for_signing"]:
            raise PolicyError("Document workflow is not approved for signing")
        if document_type not in workflow["allowed_document_types"]:
            raise PolicyError("Document type is not allowed by policy")
        if workflow.get("require_document_hash") and not document_hash:
            raise PolicyError("A document hash is required")
    return "delegated" if delegated and not direct else "direct"


def create_intent(actor: str, case_id: str, document: Path, workflow_state: str,
                  document_type: str, authorization: str, policy: dict) -> dict:
    digest = hashlib.sha256(document.read_bytes()).hexdigest()
    now = utc_now()
    lifetime = int(policy.get("limits", {}).get("intent_lifetime_seconds", 300))
    return {
        "version": "1.0",
        "actor": actor,
        "case_id": case_id,
        "document_type": document_type,
        "document_path": str(document),
        "document_sha256": digest,
        "workflow_state": workflow_state,
        "authorization": authorization,
        "nonce": secrets.token_hex(int(policy.get("limits", {}).get("nonce_bytes", 16))),
        "issued_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=lifetime)).isoformat(),
        "policy_version": policy["version"]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Local PKI-PQC authorization/signing-intent PoC")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("authorize", help="Evaluate an authorization decision")
    intent = sub.add_parser("create-intent", help="Authorize and create a one-time signing intent")
    for item in (check, intent):
        item.add_argument("--actor", required=True)
        item.add_argument("--permission", default="document:sign")
        item.add_argument("--case-id", required=True)
        item.add_argument("--workflow-state", required=True)
        item.add_argument("--document-type", default="administrative-document")
        item.add_argument("--document", required=True, type=Path)
    intent.add_argument("--output", default="build/signing-intent.json", type=Path)
    args = parser.parse_args()

    try:
        policy = load_policy()
        if not args.document.is_file():
            raise PolicyError(f"Document does not exist: {args.document}")
        digest = hashlib.sha256(args.document.read_bytes()).hexdigest()
        decision = authorize(policy, args.actor, args.permission, args.case_id,
                             args.workflow_state, args.document_type, digest)
        if args.command == "authorize":
            print(json.dumps({"allowed": True, "decision": decision, "sha256": digest}, indent=2))
            return 0
        if args.permission != "document:sign":
            raise PolicyError("Signing intent requires document:sign permission")
        result = create_intent(args.actor, args.case_id, args.document,
                               args.workflow_state, args.document_type, decision, policy)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Signing intent created: {args.output}")
        print(f"Document SHA-256: {digest}")
        print(f"Authorization: {decision}")
        return 0
    except (PolicyError, OSError, KeyError, ValueError) as exc:
        print(f"DENIED/ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
