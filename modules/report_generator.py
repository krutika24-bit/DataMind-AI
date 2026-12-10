"""Markdown report and cleaned CSV generation."""

import csv
import io
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _markdown_cell(value: Any) -> str:
    """Keep arbitrary labels and values inside a single Markdown table cell."""
    return str(value).replace("|", r"\|").replace("\r", " ").replace("\n", " ")


def _markdown_table(headers: List[str], rows: List[List[Any]]) -> str:
    header_line = "| " + " | ".join(_markdown_cell(value) for value in headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    row_lines = [
        "| " + " | ".join(_markdown_cell(value) for value in row) + " |"
        for row in rows
    ]
    return "\n".join([header_line, separator, *row_lines])


def generate_report_markdown(
    dataset_info: Dict[str, Any],
    missing_df: Optional[pd.DataFrame],
    duplicate_info: Optional[Dict[str, Any]],
    descriptive_stats: Optional[pd.DataFrame],
    correlation_insights: Optional[List[Dict[str, Any]]],
    ai_insights: Optional[str] = "",
    chart_descriptions: Optional[List[str]] = None,
) -> str:
    """Build a Markdown report from the selected, computed analysis sections."""
    sections = ["# DataMind AI · Dataset Analysis Report"]

    if dataset_info:
        sections.extend(
            [
                "## Dataset overview",
                f"- Rows: {dataset_info.get('rows', 'Not available')}",
                f"- Columns: {dataset_info.get('columns', 'Not available')}",
                f"- Memory usage: {dataset_info.get('memory_usage', 'Not available')}",
            ]
        )

    if missing_df is not None:
        sections.append("## Missing values")
        if missing_df.empty:
            sections.append("No missing values were detected.")
        else:
            sections.append(
                _markdown_table(
                    [str(column) for column in missing_df.columns],
                    missing_df.values.tolist(),
                )
            )

    if duplicate_info is not None:
        sections.extend(
            [
                "## Duplicate rows",
                f"- Count: {duplicate_info.get('count', 0)}",
                f"- Percentage: {duplicate_info.get('percentage', 0)}%",
            ]
        )

    if descriptive_stats is not None:
        sections.append("## Descriptive statistics")
        if descriptive_stats.empty:
            sections.append("No numeric columns were available for summary statistics.")
        else:
            stats_rows = [
                [index, *values]
                for index, values in zip(
                    descriptive_stats.index,
                    descriptive_stats.values.tolist(),
                )
            ]
            sections.append(
                _markdown_table(
                    ["Column", *[str(column) for column in descriptive_stats.columns]],
                    stats_rows,
                )
            )

    if correlation_insights:
        sections.append("## Correlations")
        sections.append(
            _markdown_table(
                ["Column 1", "Column 2", "Correlation", "Direction", "Strength"],
                [
                    [
                        insight.get("column_1", ""),
                        insight.get("column_2", ""),
                        insight.get("correlation", ""),
                        insight.get("direction", ""),
                        insight.get("strength", ""),
                    ]
                    for insight in correlation_insights
                ],
            )
        )
    elif correlation_insights is not None:
        sections.extend(["## Correlations", "No notable correlations were detected."])

    if ai_insights:
        sections.extend(["## AI insights and recommendations", ai_insights])

    if chart_descriptions is not None:
        sections.append("## Visualization descriptions")
        if chart_descriptions:
            sections.extend(f"- {description}" for description in chart_descriptions)
        else:
            sections.append("No chart descriptions were generated.")

    return "\n\n".join(sections).strip() + "\n"


def get_download_link(
    content: str,
    filename: str = "datamind_analysis_report.md",
) -> Tuple[bytes, str, str]:
    """Return report data and download metadata for Streamlit."""
    return content.encode("utf-8"), filename, "text/markdown"


def get_cleaned_csv_bytes(df: pd.DataFrame) -> Tuple[bytes, str, str]:
    """
    Prepare cleaned CSV bytes and neutralize spreadsheet formula prefixes.

    Values beginning with =, +, - or @ are prefixed with a space so a
    spreadsheet does not interpret uploaded text as a formula.
    """
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)
    rows = [df.columns.tolist(), *df.itertuples(index=False, name=None)]
    for row in rows:
        sanitized_row = []
        for cell in row:
            cell_string = "" if pd.isna(cell) else str(cell)
            if cell_string.startswith(("=", "+", "-", "@")):
                cell_string = " " + cell_string
            sanitized_row.append(cell_string)
        writer.writerow(sanitized_row)

    return output.getvalue().encode("utf-8"), "cleaned_dataset.csv", "text/csv"


def _safe_excel_value(value: Any) -> Any:
    """Prevent text that resembles a spreadsheet formula from being evaluated."""
    if pd.isna(value):
        return None
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def generate_excel_report(
    df: pd.DataFrame,
    dataset_info: Dict[str, Any],
    missing_df: Optional[pd.DataFrame],
    duplicate_info: Optional[Dict[str, Any]],
    descriptive_stats: Optional[pd.DataFrame],
    correlation_insights: Optional[List[Dict[str, Any]]],
    ai_insights: Optional[str] = "",
) -> Tuple[bytes, str, str]:
    """Generate a formatted Excel workbook containing report sections."""
    workbook = Workbook()
    report_sheet = workbook.active
    report_sheet.title = "Report"

    report_sheet["A1"] = "DataMind AI - Dataset Analysis Report"
    report_sheet["A1"].font = Font(size=16, bold=True, color="F1F5F9")
    report_sheet["A1"].fill = PatternFill("solid", fgColor="101827")
    report_sheet.merge_cells("A1:D1")

    row = 3
    for label, value in (
        ("Rows", dataset_info.get("rows", "Not available")),
        ("Columns", dataset_info.get("columns", "Not available")),
        ("Memory usage", dataset_info.get("memory_usage", "Not available")),
        ("Duplicate rows", duplicate_info.get("count", 0) if duplicate_info else "Not selected"),
    ):
        report_sheet.cell(row, 1, label).font = Font(bold=True, color="0F766E")
        report_sheet.cell(row, 2, _safe_excel_value(value))
        row += 1

    if ai_insights:
        report_sheet.cell(row + 1, 1, "AI insights").font = Font(bold=True, color="0F766E")
        report_sheet.cell(row + 2, 1, ai_insights)
        report_sheet.cell(row + 2, 1).alignment = Alignment(wrap_text=True, vertical="top")
        report_sheet.merge_cells(start_row=row + 2, start_column=1, end_row=row + 12, end_column=4)

    def add_dataframe_sheet(title: str, dataframe: pd.DataFrame) -> None:
        sheet = workbook.create_sheet(title)
        if dataframe.empty:
            sheet["A1"] = "No data available."
            return

        for column_index, column_name in enumerate(dataframe.columns, start=1):
            cell = sheet.cell(1, column_index, str(column_name))
            cell.font = Font(bold=True, color="F1F5F9")
            cell.fill = PatternFill("solid", fgColor="0F766E")

        for row_index, row_values in enumerate(dataframe.itertuples(index=False, name=None), start=2):
            for column_index, value in enumerate(row_values, start=1):
                sheet.cell(row_index, column_index, _safe_excel_value(value))

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for column_index in range(1, len(dataframe.columns) + 1):
            sheet.column_dimensions[get_column_letter(column_index)].width = 20

    if missing_df is not None:
        add_dataframe_sheet("Missing Values", missing_df)
    if descriptive_stats is not None:
        add_dataframe_sheet("Statistics", descriptive_stats)

    if correlation_insights:
        correlations = pd.DataFrame(
            [
                {
                    "Column 1": item.get("column_1", ""),
                    "Column 2": item.get("column_2", ""),
                    "Correlation": item.get("correlation", ""),
                    "Direction": item.get("direction", ""),
                    "Strength": item.get("strength", ""),
                }
                for item in correlation_insights
            ]
        )
        add_dataframe_sheet("Correlations", correlations)

    preview = df.head(1000).reset_index(drop=True)
    add_dataframe_sheet("Dataset Preview", preview)

    output = io.BytesIO()
    workbook.save(output)
    return output.getvalue(), "datamind_analysis_report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def generate_pdf_report(
    markdown_report: str,
) -> Tuple[bytes, str, str]:
    """Generate a simple, professional PDF from report text."""
    output = io.BytesIO()
    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="DataMind AI Dataset Analysis Report",
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DataMindTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#0F766E"),
        spaceAfter=18,
    )
    heading_style = ParagraphStyle(
        "DataMindHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "DataMindBody",
        parent=styles["BodyText"],
        textColor=colors.HexColor("#334155"),
        fontSize=9,
        leading=12,
    )

    story = []
    for block in markdown_report.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("# "):
            story.append(Paragraph(block[2:].replace("&", "&amp;"), title_style))
        elif block.startswith("## "):
            story.append(Paragraph(block[3:].replace("&", "&amp;"), heading_style))
        elif "|" in block and "\n|" in block:
            lines = [line.strip() for line in block.splitlines() if line.strip()]
            parsed_rows = []
            for line in lines:
                if set(line.replace("|", "").replace(" ", "")) <= {"-"}:
                    continue
                parsed_rows.append([cell.strip() for cell in line.strip("|").split("|")])
            if parsed_rows:
                table = Table(parsed_rows, repeatRows=1, hAlign="LEFT")
                table.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                            ("FONTSIZE", (0, 0), (-1, -1), 7),
                            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                        ]
                    )
                )
                story.extend([table, Spacer(1, 8)])
        else:
            bullets = [
                line.strip()[2:].replace("&", "&amp;")
                for line in block.splitlines()
                if line.strip().startswith("- ")
            ]
            if bullets:
                for bullet in bullets:
                    story.append(Paragraph("• " + bullet, body_style))
            else:
                text = " ".join(
                    line.strip().replace("&", "&amp;")
                    for line in block.splitlines()
                )
                story.append(Paragraph(text, body_style))

    document.build(story)
    return output.getvalue(), "datamind_analysis_report.pdf", "application/pdf"
