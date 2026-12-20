import hashlib, hmac, json, os, sys

PREFIX = "LMRG1-ZERO-TRUST-2026|"

def canon(obj: dict) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 verify_receipt.py <receipt.json>")
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        data = json.load(f)

    seal = data.get("webcrypto_sha256_seal")
    body = {k: v for k, v in data.items() if k not in {"webcrypto_sha256_seal", "hmac_sha256_seal"}}
    expected_sha = hashlib.sha256((PREFIX + canon(body)).encode("utf-8")).hexdigest()
    if not seal or not hmac.compare_digest(seal, expected_sha):
        print("FAIL SHA_MISMATCH")
        return 1

    key = os.environ.get("LMRG1_HMAC_KEY")
    if key:
        expected_hmac = hmac.new(key.encode("utf-8"), canon(body).encode("utf-8"), hashlib.sha256).hexdigest()
        sig = data.get("hmac_sha256_seal", "")
        if not sig or not hmac.compare_digest(sig, expected_hmac):
            print("FAIL HMAC_MISMATCH")
            return 1
        print(f"PASS SHA+HMAC {seal[:16]}")
        return 0

    print(f"PASS SHA_ONLY {seal[:16]}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
