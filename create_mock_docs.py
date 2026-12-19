"""Generate realistic mock US F-1 Visa application PDFs in sample_docs/."""

from pathlib import Path
from fpdf import FPDF


OUTPUT_DIR = Path(__file__).resolve().parent / "sample_docs"


def _draw_header_banner(pdf: FPDF, title: str, subtitle: str, bg_rgb: tuple[int, int, int]) -> None:
    """Draw a top banner header with title and subtitle."""
    pdf.set_fill_color(*bg_rgb)
    pdf.rect(0, 0, 210, 32, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 16)
    pdf.set_xy(15, 8)
    pdf.cell(180, 8, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 10)
    pdf.set_x(15)
    pdf.cell(180, 6, subtitle, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(20, 20, 20)


def _draw_labeled_field(pdf: FPDF, x: float, y: float, label: str, value: str, width: float = 65) -> None:
    """Draw a small uppercase field label with a bold value underneath."""
    pdf.set_xy(x, y)
    pdf.set_font("helvetica", "B", 7.5)
    pdf.set_text_color(100, 110, 125)
    pdf.cell(width, 4, label.upper(), new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(x, y + 4.2)
    pdf.set_font("helvetica", "B", 10.5)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(width, 5.5, value)


def create_passport_pdf(out_path: Path) -> None:
    """Create mock passport.pdf with an expiry date under 6 months."""
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    # Outer passport bio-page card frame
    pdf.set_fill_color(246, 248, 252)
    pdf.set_draw_color(30, 58, 138)
    pdf.set_line_width(0.8)
    pdf.rect(12, 18, 186, 132, style="DF")

    # Top passport authority bar
    pdf.set_fill_color(23, 37, 84)
    pdf.rect(12, 18, 186, 18, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 13)
    pdf.set_xy(18, 21)
    pdf.cell(120, 6, "REPUBLIC OF INDIA  |  PASSPORT")
    pdf.set_font("helvetica", "", 8.5)
    pdf.set_xy(18, 27.5)
    pdf.cell(120, 5, "PASSPORT BIOGRAPHICAL DATA PAGE (MOCK DOCUMENT)")
    pdf.set_font("helvetica", "B", 11)
    pdf.set_xy(150, 23)
    pdf.cell(42, 6, "IND  |  TYPE P", align="R")

    # Photo placeholder box
    pdf.set_fill_color(226, 232, 240)
    pdf.set_draw_color(148, 163, 184)
    pdf.set_line_width(0.4)
    pdf.rect(19, 43, 40, 50, style="DF")
    pdf.set_text_color(71, 85, 105)
    pdf.set_font("helvetica", "B", 8.5)
    pdf.set_xy(19, 63)
    pdf.cell(40, 5, "PASSPORT", align="C")
    pdf.set_xy(19, 68)
    pdf.cell(40, 5, "PHOTOGRAPH", align="C")

    # Biographical fields
    _draw_labeled_field(pdf, 66, 42, "Type / Code", "P / IND", 45)
    _draw_labeled_field(pdf, 128, 42, "Passport No.", "Z9482710", 60)

    _draw_labeled_field(pdf, 66, 56, "Full Name", "Aarav Rajesh Mehta", 120)
    _draw_labeled_field(pdf, 66, 70, "Surname", "MEHTA", 55)
    _draw_labeled_field(pdf, 128, 70, "Given Name(s)", "AARAV RAJESH", 62)

    _draw_labeled_field(pdf, 66, 84, "Nationality", "INDIAN", 55)
    _draw_labeled_field(pdf, 128, 84, "Sex", "M", 25)

    _draw_labeled_field(pdf, 19, 100, "Date of Birth", "1999-05-14", 42)
    _draw_labeled_field(pdf, 66, 100, "Place of Birth", "MUMBAI, MAHARASHTRA", 60)
    _draw_labeled_field(pdf, 134, 100, "Issuing Authority", "RPO MUMBAI", 55)

    _draw_labeled_field(pdf, 19, 114, "Date of Issue", "2017-02-11", 42)
    _draw_labeled_field(pdf, 66, 114, "Date of Expiry", "2027-02-10", 55)
    _draw_labeled_field(pdf, 134, 114, "Holder Signature", "Aarav R. Mehta", 55)

    # Machine Readable Zone (MRZ)
    pdf.set_fill_color(235, 240, 248)
    pdf.rect(12, 128, 186, 22, style="F")
    pdf.set_draw_color(180, 190, 210)
    pdf.line(12, 128, 198, 128)
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("courier", "B", 10.5)
    pdf.set_xy(17, 132)
    pdf.cell(176, 5.5, "P<INDMEHTA<<AARAV<RAJESH<<<<<<<<<<<<<<<<<<<<")
    pdf.set_xy(17, 139)
    pdf.cell(176, 5.5, "Z9482710<4IND9905147M2702109<<<<<<<<<<<<<<02")

    # Document metadata note below the card
    pdf.set_text_color(100, 116, 139)
    pdf.set_font("helvetica", "", 9)
    pdf.set_xy(15, 162)
    pdf.multi_cell(
        180,
        5,
        "Verification Summary:\n"
        "- Full Name: Aarav Rajesh Mehta\n"
        "- Date of Birth: 1999-05-14\n"
        "- Passport No: Z9482710\n"
        "- Expiry Date: 2027-02-10\n"
        "Note: Simulated F-1 visa applicant passport document for compliance testing.",
    )

    pdf.output(str(out_path))


def create_admit_letter_pdf(out_path: Path) -> None:
    """Create mock admit_letter.pdf with spelling typo and I-20 cost of $48,500."""
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    _draw_header_banner(
        pdf,
        "UNIVERSITY OF EXAMPLE",
        "Office of Graduate Admissions  |  100 Academic Way, Example City, MA 02139  |  admissions@example.edu",
        (124, 29, 36),
    )

    pdf.set_xy(15, 42)
    pdf.set_font("helvetica", "", 10.5)
    pdf.cell(100, 6, "Date: December 10, 2026")
    pdf.cell(80, 6, "Student ID: UEX-2027-88412", align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(124, 29, 36)
    pdf.cell(180, 8, "OFFICIAL LETTER OF ADMISSION - FALL 2027", new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(20, 20, 20)
    pdf.ln(3)
    pdf.set_font("helvetica", "B", 10.5)
    pdf.cell(42, 6, "Student Name:")
    pdf.set_font("helvetica", "", 10.5)
    pdf.cell(138, 6, "Aarav R. Mehtaa", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", "B", 10.5)
    pdf.cell(42, 6, "Admit Term:")
    pdf.set_font("helvetica", "", 10.5)
    pdf.cell(138, 6, "Fall 2027 (Classes begin August 25, 2027)", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", "B", 10.5)
    pdf.cell(42, 6, "Degree Program:")
    pdf.set_font("helvetica", "", 10.5)
    pdf.cell(138, 6, "Master of Science in Computer Science (F-1 Visa Eligible)", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)
    pdf.set_font("helvetica", "", 10.5)
    pdf.multi_cell(
        180,
        5.5,
        "Dear Aarav R. Mehtaa,\n\n"
        "Congratulations! On behalf of the Graduate Admissions Committee at the University of Example, "
        "I am pleased to inform you that you have been admitted to the Master of Science in Computer Science "
        "program for the Fall 2027 semester.\n\n"
        "To initiate issuance of your Form I-20 (Certificate of Eligibility for Nonimmigrant Student Status), "
        "US federal regulations require documented proof of liquid financial resources sufficient to cover "
        "your first academic year of study and living expenses.",
    )

    pdf.ln(6)
    pdf.set_font("helvetica", "B", 11)
    pdf.set_text_color(124, 29, 36)
    pdf.cell(180, 7, "Estimated 1-Year Cost of Attendance (Form I-20 Requirement)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(20, 20, 20)

    # Cost breakdown table
    rows = [
        ("Tuition and Mandatory University Fees (2 Semesters)", "$31,200"),
        ("Living Expenses (Room, Board, and Personal)", "$13,800"),
        ("Mandatory Student Health Insurance", "$2,300"),
        ("Books, Course Materials, and Supplies", "$1,200"),
    ]

    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(135, 8, "  Expense Category", border=1, fill=True)
    pdf.cell(45, 8, "Estimated Amount  ", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", "", 10)
    for label, amount in rows:
        pdf.cell(135, 7.5, f"  {label}", border=1)
        pdf.cell(45, 7.5, f"{amount}  ", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(254, 242, 242)
    pdf.set_font("helvetica", "B", 10.5)
    pdf.cell(135, 9, "  Total Estimated 1-Year Cost (I-20)", border=1, fill=True)
    pdf.cell(45, 9, "$48,500  ", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(7)
    pdf.set_font("helvetica", "", 10)
    pdf.multi_cell(
        180,
        5.5,
        "Please submit your signed financial affidavit, sponsor bank statements demonstrating at least $48,500 "
        "in liquid funds, and a copy of your valid passport biographical page through the International Student "
        "Portal prior to Form I-20 processing.",
    )

    pdf.ln(10)
    pdf.set_font("helvetica", "B", 10.5)
    pdf.cell(180, 5.5, "Dr. Elena Vance", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 9.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(180, 5, "Dean of Graduate Admissions, University of Example", new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(out_path))


def create_bank_statement_pdf(out_path: Path) -> None:
    """Create mock bank_statement.pdf with sponsor account holder and $39,200 closing balance."""
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    _draw_header_banner(
        pdf,
        "HORIZON NATIONAL BANK",
        "Official Monthly Account Statement  |  International Banking Division  |  SWIFT: HNBKUS33",
        (15, 76, 92),
    )

    # Account information box
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.rect(15, 40, 180, 34, style="DF")

    _draw_labeled_field(pdf, 20, 43, "Account Holder", "Rajesh Mehta (Father / Sponsor)", 95)
    _draw_labeled_field(pdf, 125, 43, "Statement Period", "2026-11-01 to 2026-11-30", 65)
    _draw_labeled_field(pdf, 20, 58, "Account Number", "XXXX-XXXX-4821", 55)
    _draw_labeled_field(pdf, 80, 58, "Account Type", "Premier Savings (USD)", 55)
    _draw_labeled_field(pdf, 140, 58, "Closing Balance", "$39,200", 50)

    # Balance summary cards
    pdf.set_xy(15, 82)
    pdf.set_font("helvetica", "B", 11)
    pdf.set_text_color(15, 76, 92)
    pdf.cell(180, 7, "Account Balance Summary (USD)", new_x="LMARGIN", new_y="NEXT")

    summary_cols = [
        ("Opening Balance", "$33,500"),
        ("Total Credits", "+$7,200"),
        ("Total Debits", "-$1,500"),
        ("Closing Balance", "$39,200"),
    ]
    x_pos = 15
    for idx, (title, val) in enumerate(summary_cols):
        fill_color = (236, 253, 245) if idx == 3 else (241, 245, 249)
        pdf.set_fill_color(*fill_color)
        pdf.set_draw_color(203, 213, 225)
        pdf.rect(x_pos, 90, 43, 18, style="DF")
        pdf.set_xy(x_pos + 3, 92.5)
        pdf.set_font("helvetica", "B", 7.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(37, 4, title.upper())
        pdf.set_xy(x_pos + 3, 98.5)
        pdf.set_font("helvetica", "B", 11.5)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(37, 6, val)
        x_pos += 45.6

    # Transaction history
    pdf.set_xy(15, 116)
    pdf.set_font("helvetica", "B", 11)
    pdf.set_text_color(15, 76, 92)
    pdf.cell(180, 7, "Transaction History", new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(15, 76, 92)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 9.5)
    pdf.cell(28, 8, "  Date", border=1, fill=True)
    pdf.cell(82, 8, "  Description", border=1, fill=True)
    pdf.cell(23, 8, "Debit  ", border=1, fill=True, align="R")
    pdf.cell(23, 8, "Credit  ", border=1, fill=True, align="R")
    pdf.cell(24, 8, "Balance  ", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    txns = [
        ("2026-11-01", "Opening Balance Brought Forward", "-", "-", "$33,500"),
        ("2026-11-05", "Monthly Salary Deposit - Mehta Consulting", "-", "$4,800", "$38,300"),
        ("2026-11-12", "Property Tax & Insurance Payment", "$1,100", "-", "$37,200"),
        ("2026-11-19", "Fixed Deposit Maturity Transfer", "-", "$2,400", "$39,600"),
        ("2026-11-26", "Household Utility & Card Autopay", "$400", "-", "$39,200"),
    ]

    pdf.set_text_color(20, 20, 20)
    pdf.set_font("helvetica", "", 9.5)
    for date_str, desc, debit, credit, bal in txns:
        pdf.cell(28, 7.5, f"  {date_str}", border=1)
        pdf.cell(82, 7.5, f"  {desc}", border=1)
        pdf.cell(23, 7.5, f"{debit}  ", border=1, align="R")
        pdf.cell(23, 7.5, f"{credit}  ", border=1, align="R")
        pdf.cell(24, 7.5, f"{bal}  ", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(156, 8.5, "  Closing Balance as of November 30, 2026", border=1, fill=True)
    pdf.cell(24, 8.5, "$39,200  ", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_font("helvetica", "", 9.5)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(
        180,
        5,
        "Certification: This statement certifies that Rajesh Mehta (Father / Sponsor) holds liquid funds "
        "in good standing with a closing balance of $39,200 as of November 30, 2026. Funds are available "
        "for withdrawal without restriction.\n\n"
        "Authorized Signatory: Branch Operations Manager, Horizon National Bank (Mock Document for Testing)",
    )

    pdf.output(str(out_path))


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    create_passport_pdf(OUTPUT_DIR / "passport.pdf")
    create_admit_letter_pdf(OUTPUT_DIR / "admit_letter.pdf")
    create_bank_statement_pdf(OUTPUT_DIR / "bank_statement.pdf")
    print(f"Generated 3 mock PDFs in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
