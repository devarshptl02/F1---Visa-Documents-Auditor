"""Run the offline 2-agent F-1 Visa Extractor & Auditor pipeline on sample_docs/."""

from datetime import date
import json
from pathlib import Path

from app.graph import graph


def main() -> None:
    docs_dir = Path(__file__).resolve().parent / "sample_docs"
    initial_state = {
        "docs_dir": str(docs_dir),
        "reference_date": date.today().isoformat(),
        "passport_text": "",
        "admit_text": "",
        "bank_text": "",
        "passport_data": None,
        "admit_data": None,
        "bank_data": None,
        "closing_balance_usd": None,
        "exchange_rate": None,
        "audit_report": None,
    }

    result = graph.invoke(initial_state)

    extracted_json = {
        "passport_data": result["passport_data"].model_dump(),
        "admit_data": result["admit_data"].model_dump(),
        "bank_data": {
            **result["bank_data"].model_dump(),
            "closing_balance_usd": result.get("closing_balance_usd"),
            "exchange_rate": result.get("exchange_rate"),
        },
    }

    print("=" * 72)
    print("EXTRACTED STRUCTURED JSON")
    print("=" * 72)
    print(json.dumps(extracted_json, indent=2))

    report = result["audit_report"]
    print("\n" + "=" * 72)
    print("FINAL RED-FLAG AUDIT REPORT")
    print("=" * 72)
    print(f"Audit Passed : {report.passed}")
    print(f"Red Flags    : {len(report.red_flags)}")
    print(f"Summary      : {report.summary}\n")

    for idx, flag in enumerate(report.red_flags, start=1):
        print(f"[{idx}] {flag.severity} | {flag.field}")
        print(f"    Reason: {flag.reason}")

    print("\nRaw AuditReport JSON:")
    print(json.dumps(report.model_dump(), indent=2))


if __name__ == "__main__":
    main()
