"""2-node LangGraph workflow for offline F-1 Visa document extraction and auditing."""

import calendar
from datetime import date, datetime
import json
import os
from pathlib import Path
import re
from typing import Optional, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

from app.ocr import extract_text_from_pdf
from app.schemas import AdmitData, AuditReport, BankData, PassportData, RedFlag


class VisaAuditState(TypedDict):
    """Shared state passed between extractor_agent and auditor_agent."""

    docs_dir: str
    reference_date: str
    passport_text: str
    admit_text: str
    bank_text: str
    passport_data: Optional[PassportData]
    admit_data: Optional[AdmitData]
    bank_data: Optional[BankData]
    closing_balance_usd: Optional[float]
    exchange_rate: Optional[str]
    audit_report: Optional[AuditReport]


INR_TO_USD_RATE: float = float(os.getenv("F1_INR_TO_USD_RATE", "85.0"))

_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%b-%Y",
    "%d %b %Y",
    "%d/%b/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
    "%d-%B-%Y",
    "%d %B %Y",
)


def parse_flexible_date(raw_date: str) -> date:
    """Parse dates from common international passport formats (YYYY-MM-DD, DD/MM/YYYY, DD-MMM-YYYY)."""
    cleaned = re.sub(r"\s+", " ", raw_date.strip()).strip(",.")
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: '{raw_date}'")


def normalize_currency(raw_currency: Optional[str], statement_text: str = "") -> str:
    """Normalize detected currency label or infer it from statement symbols/codes."""
    candidate = (raw_currency or "").strip().upper()
    if candidate in {"INR", "RS", "RS.", "RUPEE", "RUPEES", "INDIAN RUPEE", "₹"} or "₹" in candidate:
        return "INR"
    if candidate in {"USD", "US$", "$", "US DOLLAR", "DOLLAR", "DOLLARS"}:
        return "USD"
    if len(candidate) == 3 and candidate.isalpha():
        return candidate

    text_upper = statement_text.upper()
    if "INR" in text_upper or "₹" in statement_text or re.search(r"\bRS\.?\s*[\d,]", text_upper):
        return "INR"
    return "USD"


def convert_balance_to_usd(
    balance: float,
    currency: str,
    inr_per_usd: float = INR_TO_USD_RATE,
) -> tuple[float, Optional[str]]:
    """Convert a bank balance into USD using configured offline rates."""
    code = currency.strip().upper()
    if code == "USD":
        return round(balance, 2), None
    if code == "INR":
        if inr_per_usd <= 0:
            raise ValueError("Configured F1_INR_TO_USD_RATE must be positive.")
        return round(balance / inr_per_usd, 2), f"1 USD = {inr_per_usd:g} INR"
    raise ValueError(f"Unsupported currency '{code}' for offline USD conversion.")


def _get_llm() -> ChatOllama:
    """Create the local Ollama chat model instance."""
    return ChatOllama(model="qwen3.5:9b", temperature=0, reasoning=False)


def _add_months(source_date: date, months: int) -> date:
    """Add calendar months to a date, clamping day to the target month's length."""
    month_index = source_date.month - 1 + months
    year = source_date.year + month_index // 12
    month = month_index % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _normalize_tokens(name: str) -> list[str]:
    """Normalize a person's name into lowercase alphanumeric tokens."""
    cleaned = re.sub(r"[^a-zA-Z\s]", " ", name).lower()
    return [tok for tok in cleaned.split() if tok]


def _names_match_with_initials(passport_name: str, admit_name: str) -> bool:
    """Return True if two names match allowing middle-name initial abbreviation only."""
    p_tokens = _normalize_tokens(passport_name)
    a_tokens = _normalize_tokens(admit_name)
    if not p_tokens or not a_tokens:
        return False

    # First and last names must match character-for-character.
    if p_tokens[0] != a_tokens[0] or p_tokens[-1] != a_tokens[-1]:
        return False

    p_middle = p_tokens[1:-1]
    a_middle = a_tokens[1:-1]
    if not p_middle or not a_middle:
        return p_middle == a_middle
    if len(p_middle) != len(a_middle):
        return False

    for pm, am in zip(p_middle, a_middle):
        if pm == am:
            continue
        if len(am) == 1 and pm.startswith(am):
            continue
        if len(pm) == 1 and am.startswith(pm):
            continue
        return False
    return True


def _run_exact_python_checks(
    passport: PassportData,
    admit: AdmitData,
    bank: BankData,
    ref_date: date,
) -> tuple[list[RedFlag], Optional[float], Optional[str]]:
    """Execute deterministic Python compliance checks across the extracted data."""
    flags: list[RedFlag] = []

    # 1. Passport expiry check (< 6 months from today's date)
    try:
        expiry = parse_flexible_date(passport.expiry_date)
        six_month_cutoff = _add_months(ref_date, 6)
        days_remaining = (expiry - ref_date).days
        if expiry < ref_date:
            flags.append(
                RedFlag(
                    field="passport.expiry_date",
                    severity="HIGH",
                    reason=(
                        f"Passport {passport.passport_number} expired on {expiry.isoformat()} "
                        f"({abs(days_remaining)} days before {ref_date.isoformat()})."
                    ),
                )
            )
        elif expiry < six_month_cutoff:
            flags.append(
                RedFlag(
                    field="passport.expiry_date",
                    severity="HIGH",
                    reason=(
                        f"Passport {passport.passport_number} expires on {expiry.isoformat()}, "
                        f"which is only {days_remaining} days from {ref_date.isoformat()} "
                        f"(under the 6-month minimum cutoff of {six_month_cutoff.isoformat()})."
                    ),
                )
            )
    except ValueError:
        flags.append(
            RedFlag(
                field="passport.expiry_date",
                severity="HIGH",
                reason=f"Invalid or unparseable passport expiry date: '{passport.expiry_date}'.",
            )
        )

    # 2. Cross-document student name spelling check
    if not _names_match_with_initials(passport.full_name, admit.student_name):
        flags.append(
            RedFlag(
                field="name_mismatch",
                severity="HIGH",
                reason=(
                    f"Student name spelling mismatch: passport lists '{passport.full_name}', "
                    f"whereas admit letter lists '{admit.student_name}'."
                ),
            )
        )

    # 3. Currency conversion & financial sufficiency check
    currency = normalize_currency(bank.currency)
    usd_balance: Optional[float] = None
    exchange_rate: Optional[str] = None
    try:
        usd_balance, exchange_rate = convert_balance_to_usd(bank.closing_balance, currency)
        if usd_balance < admit.i20_estimated_cost:
            shortfall = admit.i20_estimated_cost - usd_balance
            if currency == "USD":
                balance_desc = f"${bank.closing_balance:,.2f}"
            else:
                balance_desc = (
                    f"{currency} {bank.closing_balance:,.2f} "
                    f"(${usd_balance:,.2f} USD at {exchange_rate})"
                )
            flags.append(
                RedFlag(
                    field="financial_shortfall",
                    severity="HIGH",
                    reason=(
                        f"Bank closing balance of {balance_desc} held by "
                        f"'{bank.account_holder}' is lower than the I-20 estimated 1-year cost "
                        f"(${admit.i20_estimated_cost:,.2f}) by ${shortfall:,.2f}."
                    ),
                )
            )
    except ValueError as exc:
        flags.append(
            RedFlag(
                field="financial_currency",
                severity="HIGH",
                reason=str(exc),
            )
        )

    return flags, usd_balance, exchange_rate


def extractor_agent(state: VisaAuditState) -> dict:
    """Node 1: Extract strict Pydantic JSON from passport, admit letter, and bank statement."""
    docs_dir = Path(state["docs_dir"])
    passport_text = extract_text_from_pdf(docs_dir / "passport.pdf")
    admit_text = extract_text_from_pdf(docs_dir / "admit_letter.pdf")
    bank_text = extract_text_from_pdf(docs_dir / "bank_statement.pdf")

    llm = _get_llm()

    passport_data = llm.with_structured_output(PassportData).invoke(
        [
            SystemMessage(
                content=(
                    "You are a precise document data extractor. Extract the exact fields requested "
                    "from the passport text. Preserve all spellings, IDs, and date strings verbatim."
                )
            ),
            HumanMessage(content=f"Extract PassportData from this text:\n\n{passport_text}"),
        ]
    )

    admit_data = llm.with_structured_output(AdmitData).invoke(
        [
            SystemMessage(
                content=(
                    "You are a precise document data extractor. Extract the exact fields requested "
                    "from the university admission letter. CRITICAL: Preserve the student_name spelling "
                    "character-for-character as printed (do NOT correct typos). Return i20_estimated_cost "
                    "as a plain number."
                )
            ),
            HumanMessage(content=f"Extract AdmitData from this text:\n\n{admit_text}"),
        ]
    )

    bank_data = llm.with_structured_output(BankData).invoke(
        [
            SystemMessage(
                content=(
                    "You are a precise document data extractor. Extract the exact fields requested "
                    "from the bank statement text. Preserve the account_holder string verbatim, "
                    "return closing_balance as a plain number in its original currency, and detect "
                    "the 3-letter ISO currency code (e.g., USD, INR)."
                )
            ),
            HumanMessage(content=f"Extract BankData from this text:\n\n{bank_text}"),
        ]
    )
    bank_data = bank_data.model_copy(
        update={"currency": normalize_currency(bank_data.currency, bank_text)}
    )

    return {
        "passport_text": passport_text,
        "admit_text": admit_text,
        "bank_text": bank_text,
        "passport_data": passport_data,
        "admit_data": admit_data,
        "bank_data": bank_data,
    }


def auditor_agent(state: VisaAuditState) -> dict:
    """Node 2: Run exact Python checks and LLM cross-checks to build the AuditReport."""
    passport = state["passport_data"]
    admit = state["admit_data"]
    bank = state["bank_data"]
    if passport is None or admit is None or bank is None:
        raise ValueError("Missing extracted document data before auditor_agent execution.")

    ref_date_str = state.get("reference_date") or date.today().isoformat()
    ref_date = date.fromisoformat(ref_date_str)

    # 1. Exact Python checks
    python_flags, usd_balance, exchange_rate = _run_exact_python_checks(
        passport, admit, bank, ref_date
    )

    # 2. LLM cross-document audit
    llm = _get_llm()
    extracted_payload = {
        "reference_date": ref_date.isoformat(),
        "passport_data": passport.model_dump(),
        "admit_data": admit.model_dump(),
        "bank_data": {
            **bank.model_dump(),
            "closing_balance_usd": usd_balance,
            "exchange_rate": exchange_rate,
        },
        "deterministic_checks": [flag.model_dump() for flag in python_flags],
    }

    llm_report: AuditReport = llm.with_structured_output(AuditReport).invoke(
        [
            SystemMessage(
                content=(
                    "You are an F-1 US Student Visa compliance auditor. Review the extracted document "
                    "JSON and deterministic check findings relative to reference_date. Cross-check for:\n"
                    "1. Passport expiring within 6 months of reference_date\n"
                    "2. Name spelling mismatches across passport and admit letter\n"
                    "3. Bank closing balance lower than I-20 estimated cost\n"
                    "4. Any additional inconsistencies (e.g., sponsor relationship or term mismatches).\n"
                    "Produce a concise AuditReport preserving all confirmed red flags."
                )
            ),
            HumanMessage(content=json.dumps(extracted_payload, indent=2)),
        ]
    )

    # Merge deterministic Python findings with any non-overlapping LLM findings.
    merged_flags: list[RedFlag] = list(python_flags)
    covered_categories = {flag.field for flag in python_flags}

    def _category_of(field_name: str) -> str:
        low = field_name.lower()
        if "expir" in low or "passport" in low:
            return "passport.expiry_date"
        if "name" in low or "spell" in low or "mismatch" in low:
            return "name_mismatch"
        if "balance" in low or "cost" in low or "fund" in low or "shortfall" in low or "financial" in low:
            return "financial_shortfall"
        return low

    for llm_flag in llm_report.red_flags:
        cat = _category_of(llm_flag.field)
        if cat not in covered_categories:
            covered_categories.add(cat)
            merged_flags.append(llm_flag)

    final_report = AuditReport(
        passed=len(merged_flags) == 0,
        red_flags=merged_flags,
        summary=llm_report.summary,
    )

    return {
        "closing_balance_usd": usd_balance,
        "exchange_rate": exchange_rate,
        "audit_report": final_report,
    }


def build_graph():
    """Compile and return the 2-node F-1 Visa extractor & auditor LangGraph workflow."""
    workflow = StateGraph(VisaAuditState)
    workflow.add_node("extractor_agent", extractor_agent)
    workflow.add_node("auditor_agent", auditor_agent)
    workflow.add_edge(START, "extractor_agent")
    workflow.add_edge("extractor_agent", "auditor_agent")
    workflow.add_edge("auditor_agent", END)
    return workflow.compile()


graph = build_graph()
