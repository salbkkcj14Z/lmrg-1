import hashlib, json, re, sqlite3

def norm_entity(name: str) -> str:
    s = name.lower()
    s = re.sub(r"\bc/o\b.*", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return re.sub(r"\s+", " ", s)

def canonical_payload(obj: dict) -> str:
    normalized = dict(obj)
    if "entity_name" in normalized:
        normalized["entity_name"] = norm_entity(str(normalized["entity_name"]))
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"))

def gate_record(db_path: str, record: dict) -> tuple[int, str]:
    stack_id = record["stack_id"]
    entity_key = norm_entity(record.get("entity_name", ""))
    ts = record["evaluated_utc"]
    idem_key = f"{stack_id}|{entity_key}|{ts}"
    payload_hash = hashlib.sha256(canonical_payload(record).encode("utf-8")).hexdigest()

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS ledger (idem_key TEXT PRIMARY KEY, payload_hash TEXT NOT NULL)"
    )
    row = conn.execute("SELECT payload_hash FROM ledger WHERE idem_key = ?", (idem_key,)).fetchone()
    if row is None:
        conn.execute("INSERT INTO ledger VALUES (?, ?)", (idem_key, payload_hash))
        conn.commit()
        conn.close()
        return 200, f"COMMITTED:{idem_key}"
    conn.close()
    if row[0] == payload_hash:
        return 200, f"ALREADY_APPLIED:{idem_key}"
    return 409, f"CONFLICT_HOLD:{idem_key}"

if __name__ == "__main__":
    db = "ledger.sqlite3"
    r1 = {"stack_id": "financial", "entity_name": "Midland Funding", "evaluated_utc": "2026-12-20T19:00:00Z", "amount": 1200}
    r2 = {"stack_id": "financial", "entity_name": "Midland Funding c/o Midland Funding", "evaluated_utc": "2026-12-20T19:00:00Z", "amount": 1200}
    r3 = {"stack_id": "financial", "entity_name": "Midland Funding", "evaluated_utc": "2026-12-20T19:00:00Z", "amount": 9999}
    for label, rec in [("first", r1), ("alias_replay", r2), ("conflict", r3)]:
        code, msg = gate_record(db, rec)
        print(f"{label:12s} -> {code} {msg}")
