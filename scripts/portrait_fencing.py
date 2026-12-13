"""Issue 21 experimental fenced queue. Pure state transitions; NOT a live dispatcher.

Caller must supply durable compare-and-swap publication, authenticated capacity,
isolated secret storage and a reviewed release. No image or filesystem calls.
"""
import copy
import hashlib
import hmac
import secrets


class FenceError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise FenceError(message)


def digest(token):
    require(isinstance(token, bytes) and len(token) == 32, "Expected private 256-bit token")
    return hashlib.sha256(token).hexdigest()


def new_token():
    return secrets.token_bytes(32)


def migrate(legacy, manifest):
    """Keep v1 evidence unchanged; reserve every legacy identity permanently."""
    require(legacy["schema_version"] == 1, "Expected v1 ledger")
    ids = [entry["person_id"] for entry in manifest["entries"]]
    require(len(ids) == manifest["total"] == len(set(ids)), "Invalid finite manifest")
    require(set(legacy["assignments"]) <= set(ids), "Legacy assignment outside manifest")
    allowed = {"saved", "spent-no-original", "dispatched", "assigned", "claimed", "reserved"}
    require(all(row["state"] in allowed for row in legacy["assignments"].values()), "Unknown legacy state")
    return {"schema_version": 2, "revision": 0, "last_at": None, "legacy": copy.deepcopy(legacy),
            "eligible": ids, "jobs": {}, "occurrences": [], "activation": False}


def historical_ids(legacy, key):
    rows = list(legacy["assignments"].values())
    rows.extend(item["assignment"] for item in legacy.get("retired_zero_call_assignments", {}).values())
    return {row[key] for row in rows if key in row}


def transaction(state, expected_revision, now):
    require(state["schema_version"] == 2 and state["activation"] is False, "Prototype only")
    require(state["revision"] == expected_revision, "Stale revision")
    require(type(now) is int and (state["last_at"] is None or now >= state["last_at"]),
            "Invalid or regressing queue clock")
    result = copy.deepcopy(state)
    result["last_at"] = now
    result["revision"] += 1
    return result


def claim(state, expected_revision, worker, occurrence, token, *, limit, now, ttl):
    """Claim next identity, once per occurrence. Token must be invocation-private."""
    s = transaction(state, expected_revision, now)
    require(worker in {"000004", "000005"}, "Unknown worker")
    require(isinstance(occurrence, str) and occurrence, "Missing occurrence")
    require(occurrence not in s["occurrences"] and
            occurrence not in historical_ids(s["legacy"], "run"),
            "Occurrence already used")
    require(type(now) is int and type(ttl) is int and 0 < ttl <= 3600, "Invalid lease")
    require(type(limit) is int and limit > 0, "Require explicit remaining capacity")
    outstanding = sum(r["state"] in {"reserved", "dispatched"} for r in s["legacy"]["assignments"].values())
    outstanding += sum(r["state"] in {"reserved", "dispatched", "consumed", "quarantined-dispatch"}
                       for r in s["jobs"].values())
    # Claim reserves capacity conservatively even before authorization.
    outstanding += sum(r["state"] == "claimed" for r in s["jobs"].values())
    require(limit > outstanding, "Insufficient remaining capacity")
    require(not any(r["worker"] == worker and r["state"] in {"claimed", "reserved", "dispatched", "consumed"}
                    for r in s["jobs"].values()), "Worker already active")
    require(not any(r["worker"] == worker and r["state"] in {"assigned", "claimed", "reserved", "dispatched"}
                    for r in s["legacy"]["assignments"].values()), "Legacy worker held")
    person = next((p for p in s["eligible"] if p not in s["legacy"]["assignments"] and p not in s["jobs"]), None)
    require(person is not None, "Queue exhausted")
    fingerprint = digest(token)
    require(all(r["fence"] != fingerprint for r in s["jobs"].values()), "Token reused")
    s["jobs"][person] = {"worker": worker, "occurrence": occurrence, "fence": fingerprint,
                         "state": "claimed", "claimed_at": now, "last_at": now, "expires": now + ttl}
    s["occurrences"].append(occurrence)
    return s, person


def advance(state, expected_revision, person, token, action, *, now, dispatch=None):
    s = transaction(state, expected_revision, now)
    row = s["jobs"].get(person)
    require(row is not None and hmac.compare_digest(row["fence"], digest(token)), "Wrong invocation fence")
    require(type(now) is int and now >= row["last_at"], "Invalid or regressing clock")
    row["last_at"] = now
    require(now < row["expires"], "Lease expired")
    if action == "reserve":
        require(row["state"] == "claimed", "Invalid reservation")
        row["state"] = "reserved"
    elif action == "authorize":
        require(row["state"] == "reserved" and isinstance(dispatch, str) and dispatch, "Invalid dispatch")
        require(all(r.get("dispatch") != dispatch for r in s["jobs"].values()) and
                dispatch not in historical_ids(s["legacy"], "dispatch"), "Dispatch reused")
        row.update(state="dispatched", dispatch=dispatch)
    elif action == "consume":
        require(row["state"] == "dispatched" and row["dispatch"] == dispatch, "Invalid or consumed dispatch")
        row["state"] = "consumed"
    else:
        raise FenceError("Unknown action")
    return s


def prepare_record(state, expected_revision, person, token, *, now, dispatch):
    """Check late-result ownership; the artifact validator alone may set saved."""
    s = transaction(state, expected_revision, now)
    row = s["jobs"][person]
    require(hmac.compare_digest(row["fence"], digest(token)), "Wrong invocation fence")
    require(type(now) is int and now >= row["last_at"], "Invalid or regressing clock")
    require(row["state"] == "consumed" or (row["state"] == "quarantined-dispatch" and row["consumed"]),
            "No consumed dispatch")
    require(row["dispatch"] == dispatch, "Wrong dispatch")
    row["last_at"] = now
    return s


def quarantine(state, expected_revision, person, *, now):
    """Never recycle an uncertain person or erase a possible charge."""
    s = transaction(state, expected_revision, now)
    row = s["jobs"].get(person)
    require(row is not None and type(now) is int and now >= row["expires"], "Lease not expired")
    require(row["state"] in {"claimed", "reserved", "dispatched", "consumed"}, "Not active")
    prior = row["state"]
    row.update(state="quarantined-dispatch" if prior in {"reserved", "dispatched", "consumed"}
               else "quarantined-claim", consumed=prior == "consumed", previous_state=prior, last_at=now)
    return s
