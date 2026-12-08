"""Create a one-page monitoring report from the case tracker."""
from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

FOLDER = Path(__file__).parent
TRACKER = FOLDER / "whistleblowing-case-tracker.xlsx"
REPORT = FOLDER / "monitoring_report.xlsx"
STAGES = ["1 Checking", "2 Clarification", "3 Follow-up", "4 Documentation"]
NAVY = "1F3A5F"


def read_settings():
    sheet = load_workbook(TRACKER)["Overview"]
    value = sheet["B4"].value
    # A formula such as =TODAY() means: use today's date.
    review = date.today() if isinstance(value, str) else value
    return pd.Timestamp(review), int(sheet["B5"].value), int(sheet["B6"].value)


def status(contactable, done, due, review, window):
    if contactable != "Yes":
        return "Not possible"
    if pd.notna(done):
        return "Done" if done <= due else "Done late"
    if review > due:
        return "Overdue"
    return "Due soon" if (due - review).days <= window else "On track"


def load_cases():
    cases = pd.read_excel(TRACKER, sheet_name="Cases", usecols="A:J")
    cases = cases.dropna(subset=["Received on"])
    for column in ["Received on", "Acknowledged on", "Feedback sent on", "Closed on"]:
        cases[column] = pd.to_datetime(cases[column])
    return cases


def find_actions(cases, review, ack_window, feedback_window):
    actions = []
    for _, case in cases.iterrows():
        received, acknowledged = case["Received on"], case["Acknowledged on"]
        ack_due = received + pd.Timedelta(days=7)
        if pd.notna(acknowledged):
            feedback_due = acknowledged + pd.DateOffset(months=3)
        else:
            feedback_due = received + pd.DateOffset(months=3) + pd.Timedelta(days=7)
        checks = [
            ("Acknowledgement", acknowledged, ack_due, ack_window),
            ("Feedback", case["Feedback sent on"], feedback_due, feedback_window),
        ]
        for name, done, due, window in checks:
            result = status(case["Reporter contactable?"], done, due, review, window)
            if result in ("Overdue", "Due soon"):
                actions.append([case["Case ID"], case["Stage"], case["Handler (code)"],
                                name, due.date(), (due - review).days, result])
    # Overdue items first, then by due date.
    return sorted(actions, key=lambda row: (row[6] != "Overdue", row[4]))


def header(sheet, row, titles):
    for column, title in enumerate(titles, start=1):
        cell = sheet.cell(row, column, title)
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color=NAVY)


def line(sheet, row, values):
    for column, value in enumerate(values, start=1):
        cell = sheet.cell(row, column, value)
        cell.font = Font(name="Arial", size=10)
        cell.alignment = Alignment(horizontal="left")
        if isinstance(value, date):
            cell.number_format = "dd.mm.yyyy"


def write_report(cases, actions, review):
    book = Workbook()
    sheet = book.active
    sheet.title = "Report"
    sheet.sheet_view.showGridLines = False
    for letter, width in zip("ABCDEFG", [28, 18, 10, 18, 13, 11, 12]):
        sheet.column_dimensions[letter].width = width

    sheet["A1"] = "Whistleblowing Monitoring Report"
    sheet["A1"].font = Font(name="Arial", size=16, bold=True, color=NAVY)
    sheet["A2"] = f"As of {review:%d %B %Y}. Fictional data."
    sheet["A2"].font = Font(name="Arial", italic=True, color="667085")

    open_cases = cases[cases["Stage"] != "Closed"]
    count = lambda name, result: sum(a[3] == name and a[6] == result for a in actions)
    figures = [
        ("Total cases", len(cases)),
        ("Closed cases", len(cases) - len(open_cases)),
        ("Open cases", len(open_cases)),
        ("Acknowledgement overdue", count("Acknowledgement", "Overdue")),
        ("Acknowledgement due soon", count("Acknowledgement", "Due soon")),
        ("Feedback overdue", count("Feedback", "Overdue")),
        ("Feedback due soon", count("Feedback", "Due soon")),
    ]
    header(sheet, 4, ["Key figures", "Cases"])
    for row, figure in enumerate(figures, start=5):
        line(sheet, row, figure)

    header(sheet, 13, ["Open cases by stage", "Cases"])
    for row, stage in enumerate(STAGES, start=14):
        line(sheet, row, [stage, int((open_cases["Stage"] == stage).sum())])

    chart = BarChart()
    chart.type = "bar"
    chart.title = "Open cases by stage"
    chart.legend = None
    chart.add_data(Reference(sheet, min_col=2, min_row=14, max_row=17))
    chart.set_categories(Reference(sheet, min_col=1, min_row=14, max_row=17))
    chart.series[0].graphicalProperties.solidFill = NAVY
    chart.x_axis.scaling.orientation = "maxMin"
    chart.y_axis.crosses = "max"
    chart.y_axis.majorGridlines = None
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.roundedCorners = False
    chart.title.overlay = False
    chart.width, chart.height = 10.5, 6.5
    sheet.add_chart(chart, "D4")

    sheet["A19"] = "Action list"
    sheet["A19"].font = Font(name="Arial", size=12, bold=True, color=NAVY)
    header(sheet, 20, ["Case ID", "Stage", "Handler", "Deadline", "Due date", "Days left", "Status"])
    for row, action in enumerate(actions, start=21):
        line(sheet, row, action)
        colour = "FDE2E1" if action[6] == "Overdue" else "FEF3C7"
        sheet.cell(row, 7).fill = PatternFill("solid", start_color=colour)

    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    book.save(REPORT)


if __name__ == "__main__":
    review_date, ack_window, feedback_window = read_settings()
    case_data = load_cases()
    action_list = find_actions(case_data, review_date, ack_window, feedback_window)
    write_report(case_data, action_list, review_date)
    print(f"Report written to {REPORT.name}: {len(case_data)} cases, {len(action_list)} actions.")
