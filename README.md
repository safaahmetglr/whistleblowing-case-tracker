# Whistleblowing Case Tracker

**Which whistleblowing cases need action, and by when?**

A small compliance process prototype: an Excel tracker calculates the deadlines of each case, a Python script turns the data into a monitoring report, and a side experiment tests AI topic suggestions. All data is fictional.

| | |
|---|---|
| **Problem** | After a report arrives, several deadlines run at once. In a manual list they are easy to miss. |
| **Solution** | One tracker with fixed process stages, calculated deadlines and a ready-made report. |
| **Tools** | Excel, Python (pandas, openpyxl), Google Colab, a pretrained language model |
| **Data** | 30 synthetic cases, review date 8 December 2026 |
| **Status** | Prototype for demonstration, not tested on real data |

## What it shows

- **Process standardisation:** every case follows the same stages and categories, chosen from drop-down lists.
- **Automation:** deadlines and status are calculated, and the report is created with one command.
- **Reporting and visualisation:** key figures, charts and a list of cases that need action.
- **Careful use of AI:** the model only suggests, its weak results are shown, and a person checks every case.

## Overview in Excel

Overdue and upcoming deadlines, cases by stage and cases by topic.

![Overview sheet of the tracker](docs/overview.png)

## Monitoring report

In the example data, 12 of 30 cases are open. 3 deadlines are overdue and 4 are due soon. The action list puts overdue items first.

![Monitoring report with the action list](docs/report.png)

## The process

```mermaid
flowchart LR
    A[Report arrives through a secure channel] --> B[1 Checking]
    B --> C[2 Clarification of facts]
    C --> D[3 Follow-up measures]
    D --> E[4 Documentation]
    E --> F[Closed]
```

## Deadline rules

Based on the German Whistleblower Protection Act (HinSchG).

| Date | Rule | Source |
|---|---|---|
| Acknowledge by | 7 days after receipt | [§ 17(1)](https://www.gesetze-im-internet.de/hinschg/__17.html) |
| Feedback by | 3 months after acknowledgement, or 3 months and 7 days after receipt if none was sent | [§ 17(2)](https://www.gesetze-im-internet.de/hinschg/__17.html) |
| Delete after | 3 years after closure (longer only where justified) | [§ 11(5)](https://www.gesetze-im-internet.de/hinschg/__11.html) |

Each deadline gets a status: *On track*, *Due soon*, *Overdue*, *Done*, *Done late*, or *Not possible* if the reporter cannot be contacted.

## Files

| File | Content |
|---|---|
| `whistleblowing-case-tracker.xlsx` | The tracker: `Overview`, `Cases` and `About` sheets |
| `generate_report.py` | Reads the tracker and creates the monitoring report |
| `monitoring_report.xlsx` | Example report |
| `pipeline.ipynb` | AI side experiment, with saved results |

## How to use

1. Open `whistleblowing-case-tracker.xlsx`.
2. Add cases in the yellow columns of the `Cases` sheet. The other columns calculate automatically.
3. Check the `Overview` sheet. Change the review date there, or enter `=TODAY()`.
4. For a report, save the tracker and run:

```
pip install pandas openpyxl
python generate_report.py
```

## Side experiment: AI topic suggestion

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/safaahmetglr/whistleblowing-case-tracker/blob/main/pipeline.ipynb)

[`pipeline.ipynb`](pipeline.ipynb) runs without any input. The saved results can be read without running it.

```mermaid
flowchart LR
    A[Fictional reports] --> B[AI suggests topic] --> C[Copy of tracker] --> D[Monitoring report] --> E[Person checks each case]
```

Model: [deberta-v3-base-zeroshot-v2.0](https://huggingface.co/MoritzLaurer/deberta-v3-base-zeroshot-v2.0), used as it is, without training. If its score is below 0.60, the case is marked *Needs human review*.

| Test sentences | Matched the expected result |
|---|---|
| 10 written while building the notebook | 8 |
| 6 written afterwards | 2 |

**Conclusion:** not reliable enough for real use, especially for fraud. In these tests the misses were marked *Needs human review* instead of receiving a wrong topic, but such a small test does not guarantee that.

## Design decisions

- **As little data as possible:** no names, contact details or report texts, only case codes, dates and categories.
- **Not a reporting channel:** reports are assumed to arrive through a secure system.
- **Every report is logged:** unclear ones too, because the deadlines start on receipt.
- **Excel first:** non-technical users can open and read it without installing anything new.

## Limitations

- An Excel file has no access control or audit trail.
- Deadlines are not adjusted for weekends or public holidays, and waived acknowledgements are not modelled.
- The report script and the notebook are started manually.

## Possible next steps

- A Power Automate reminder before each deadline
- A SharePoint list with restricted access instead of a single file
- A Power BI view of the same figures

---

Independent student project. Not legal advice.
