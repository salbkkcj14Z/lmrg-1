# LMRG-1 Audit & Merge-Gate Harness
- `verify_receipt.py`: Zero-dependency canonical SHA-256 (`LMRG1-ZERO-TRUST-2026|`) and optional `HMAC-SHA256` verifier (`LMRG1_HMAC_KEY`).
- `fuzz_gate.py`: Boundary and malformed-payload checks for cold-chain envelopes.
- `idempotency_gate.py`: SQLite-backed composite key gate (`stack_id|norm_entity|evaluated_utc`) that commits new records (`200 COMMITTED`), no-ops identical alias replays (`200 ALREADY_APPLIED`), and holds conflicting payloads (`409 CONFLICT_HOLD`).
- `audit_proof.txt`: Timestamped Crostini verification log (2026-12-20).
- Provenance: ORCID `0009-0008-9147-8697`; Zenodo DOIs `10.5281/zenodo.24301371` (v4) and `10.5281/zenodo.24546452` (v5). Local CLI gates are not part of the Zenodo zip archive.
- Stack note: Zenodo v5 documents the 5-stack baseline; the remaining 4 stacks in the live MCP engine are pending a future release.
- Scope limits: SHA-256 runs before HMAC; `dev-audit-key-change-me` is fixture-only; cryptographic checks do not replace upstream sensor truth or authoritative identity resolution.
