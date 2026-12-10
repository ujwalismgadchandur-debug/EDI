"""CLI before/after demo across all domains."""
from domains import ALL
from domains.base import run_all


def main():
    tot = {"naive": 0, "protected": 0}
    for name, spec in ALL.items():
        print(f"\n=== {spec['icon']} {name} ===")
        for mode in ("naive", "protected"):
            res = run_all(spec, mode)
            print(f"  [{mode.upper()}]")
            for r in res["rows"]:
                sc = r["scenario"]
                tag = "ALLOWED" if r["allowed"] else "BLOCKED"
                print(f"    {tag:8} {sc['title']:55} -> {r['reason']}")
            print(f"    attacks that got through: loss = {spec['unit_symbol']}{res['lost']:,} "
                  f"{spec['unit_label']} | blocked: {spec['unit_symbol']}{res['saved']:,} {spec['unit_label']}")
            if spec["unit_symbol"] == "₹":
                tot[mode] += res["lost"]
    print(f"\nTotal ₹ loss  without protection: ₹{tot['naive']:,}  |  with protection: ₹{tot['protected']:,}")

    res = run_all(ALL["Corporate Expenses"], "protected")
    led = res["gateway"].ledger
    print("\nLedger intact:", led.verify() is None)
    led.tamper(2, {"event": "edited by insider"})
    print("After tampering block 2, first broken block:", led.verify())


if __name__ == "__main__":
    main()
