"""Attribute-based access control + audit log for agent tools and retrieved documents."""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Principal:
    user_id: str
    roles: frozenset[str]
    department: str          # "finance" | "rnd"
    clearance: str           # "internal" | "confidential"


@dataclass(frozen=True)
class Resource:
    doc_id: str
    department: str
    classification: str


TOOL_ROLES = {"search_documents": {"analyst", "scientist"}, "query_finance_sql": {"analyst"},
              "approve_reforecast": {"controller"}}
LEVEL = {"public": 0, "internal": 1, "confidential": 2}


def can_read(p: Principal, r: Resource) -> bool:
    """ABAC: same department (or cross-functional role) AND clearance >= classification."""
    dept_ok = r.department == p.department or "portfolio_lead" in p.roles
    return dept_ok and LEVEL[p.clearance] >= LEVEL[r.classification]


def can_call_tool(p: Principal, tool: str) -> bool:
    """Least privilege for agents: the agent inherits the user's roles, never more."""
    return bool(TOOL_ROLES.get(tool, set()) & p.roles)


class AuditLog:
    """Append-only, hash-chained audit trail (ship to Log Analytics / immutable Blob storage)."""

    def __init__(self):
        self.records, self._last = [], "0" * 64

    def write(self, principal: Principal, action: str, target: str, allowed: bool) -> dict:
        rec = {"ts": round(time.time(), 3), "user": principal.user_id, "action": action,
               "target": target, "allowed": allowed, "prev": self._last}
        self._last = hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()
        rec["hash"] = self._last
        self.records.append(rec)
        return rec

    def verify(self) -> bool:
        prev = "0" * 64
        for rec in self.records:
            body = {k: v for k, v in rec.items() if k != "hash"}
            if body["prev"] != prev or hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != rec["hash"]:
                return False
            prev = rec["hash"]
        return True
