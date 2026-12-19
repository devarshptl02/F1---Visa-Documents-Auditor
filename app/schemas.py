"""Strict Pydantic schemas for F-1 Visa document extraction and auditing."""

from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class PassportData(BaseModel):
    """Structured biographical data extracted from an applicant's passport."""

    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(..., description="Full name of the passport holder.")
    dob: str = Field(..., description="Date of birth in YYYY-MM-DD format.")
    passport_number: str = Field(..., description="Passport number.")
    expiry_date: str = Field(
        ..., description="Passport expiry date (e.g., YYYY-MM-DD, DD/MM/YYYY, or DD-MMM-YYYY)."
    )
    nationality: Optional[str] = Field(default=None, description="Nationality of the passport holder.")


class AdmitData(BaseModel):
    """Structured admission and I-20 cost data extracted from a university admit letter."""

    model_config = ConfigDict(extra="forbid")

    university_name: str = Field(..., description="Name of the admitting university.")
    admit_term: str = Field(..., description="Admission term, e.g., Fall 2027.")
    student_name: str = Field(..., description="Student name exactly as printed on the admit letter.")
    i20_estimated_cost: float = Field(
        ..., description="Total estimated 1-year I-20 cost in USD as a numeric value."
    )
    program: Optional[str] = Field(default=None, description="Admitted degree program.")


class BankData(BaseModel):
    """Structured financial sponsorship data extracted from a bank statement."""

    model_config = ConfigDict(extra="forbid")

    account_holder: str = Field(
        ..., description="Account holder name and relationship if specified."
    )
    closing_balance: float = Field(
        ..., description="Closing account balance in its original currency as a numeric value."
    )
    currency: str = Field(
        default="USD",
        description="3-letter ISO currency code of the bank statement balance (e.g., USD, INR).",
    )
    bank_name: Optional[str] = Field(default=None, description="Issuing bank name.")
    statement_period: Optional[str] = Field(default=None, description="Statement date range.")


class RedFlag(BaseModel):
    """Single compliance or discrepancy red flag identified during audit."""

    model_config = ConfigDict(extra="forbid")

    field: str = Field(..., description="Document field or compliance check that failed.")
    severity: Literal["HIGH", "MEDIUM", "LOW"] = Field(
        ..., description="Severity level of the red flag."
    )
    reason: str = Field(..., description="Detailed explanation of the issue found.")


class AuditReport(BaseModel):
    """Final F-1 Visa document audit report."""

    model_config = ConfigDict(extra="forbid")

    passed: bool = Field(..., description="True only if zero red flags were detected.")
    red_flags: list[RedFlag] = Field(
        default_factory=list, description="List of detected red flags."
    )
    summary: str = Field(..., description="Overall summary of the audit findings.")
