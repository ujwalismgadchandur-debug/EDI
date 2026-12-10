"""CLI before/after demo across all domains."""
from domains import ALL
from domains.base import run_all
from core.anchor import verify_against_anchor


def main():
    money_totals = {"naive": 0, "protected": 0}
    hospital_totals = {"naive": 0, "protected": 0}
    for name, spec in ALL.items():
        print(f"\n=== {spec['icon']} {name} ===")
        for mode in ("naive", "protected"):
            res = run_all(spec, mode)
            print(f"  [{mode.upper()}]")
            for r in res["rows"]:
                sc = r["scenario"]
                tag = "ALLOWED" if r["allowed"] else "BLOCKED"
                print(f"    {tag:8} {sc['title']:55} -> {r['reason']}")
            print(f"    illustrative assumed impact: {spec['unit_symbol']}{res['lost']:,} "
                  f"{spec['unit_label']} | illustrative impact blocked: "
                  f"{spec['unit_symbol']}{res['saved']:,} {spec['unit_label']}")
            if spec["unit_label"] == "money":
                money_totals[mode] += res["lost"]
            elif spec["name"] == "Hospital":
                hospital_totals[mode] += res["lost"]
    print("\nIllustrative assumed monetary impact (corporate + bank): "
          f"without protection ₹{money_totals['naive']:,} | with protection ₹{money_totals['protected']:,}")
    print("Hospital illustrative assumed harm or fine (reported separately): "
          f"without protection ₹{hospital_totals['naive']:,} | with protection ₹{hospital_totals['protected']:,}")

    print("\nLedger tamper demonstrations (pinned key and exported anchor):")
    for label in ("edit", "edit and rehash", "truncate"):
        res = run_all(ALL["Corporate Expenses"], "protected")
        led = res["gateway"].ledger
        anchor = res["anchor"]
        trusted_key = led.public_key
        print(f"  intact before {label}: {verify_against_anchor(led, anchor, trusted_key) is None}")
        if label == "edit":
            led.tamper(2, {"event": "edited by insider"})
        elif label == "edit and rehash":
            led.tamper_and_rehash(2, {"event": "edited and rehashed"})
        else:
            del led.blocks[max(1, len(led.blocks) - 2):]
        print(f"  first failed block after {label}: "
              f"{verify_against_anchor(led, anchor, trusted_key)}")


if __name__ == "__main__":
    main()
