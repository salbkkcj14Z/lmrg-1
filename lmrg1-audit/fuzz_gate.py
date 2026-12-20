import json, math

def evaluate_coldchain(raw_text: str) -> tuple[int, str]:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return 422, f"INVALID_JSON:{exc.msg}"
    if not isinstance(payload, dict):
        return 422, "PAYLOAD_NOT_OBJECT"
    temp = payload.get("coil_temp_c")
    if isinstance(temp, bool) or not isinstance(temp, (int, float)) or not math.isfinite(temp):
        return 422, "NON_FINITE_OR_INVALID_TEMP"
    lo, hi = -22.0, -15.0
    if temp < lo or temp > hi:
        return 422, f"BOUNDARY_EXCURSION:{temp}"
    return 200, "ALLOW"

CASES = {
    "nominal": ('{"coil_temp_c": -18.5}', 200),
    "lower_edge": ('{"coil_temp_c": -22.0}', 200),
    "upper_edge": ('{"coil_temp_c": -15.0}', 200),
    "defrost_attack": ('{"coil_temp_c": 42.0}', 422),
    "bool_trap": ('{"coil_temp_c": true}', 422),
    "missing_field": ('{}', 422),
    "truncated_json": ('{"coil_temp_c": -18.', 422),
    "nan_literal": ('{"coil_temp_c": NaN}', 422),
}

fails = 0
for name, (raw, expected) in CASES.items():
    code, reason = evaluate_coldchain(raw)
    ok = code == expected
    fails += 0 if ok else 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name:15s} -> {code} ({reason})")
raise SystemExit(1 if fails else 0)
