# Whistleblowing Case Tracker

A simple Excel tracker for one compliance process: which whistleblowing cases need action, and by when? Demo with fictional data.

![Overview sheet of the tracker](docs/overview.png)

![Monitoring report with the action list](docs/report.png)

## Why

A reporting channel is only the start. After a report arrives, someone has to confirm receipt, give feedback and eventually delete the records, each by a different date. This tracker shows which cases need attention.

## Process

```mermaid
flowchart LR
    A[Report arrives through a secure channel] --> B[1 Checking]
    B --> C[2 Clarification of facts]
    C --> D[3 Follow-up measures]
    D --> E[4 Documentation]
    E --> F[Closed]
```

## Rules built in

| Date | Rule | Source |
|---|---|---|
| Acknowledge by | 7 days after receipt | [HinSchG § 17(1)](https://www.gesetze-im-internet.de/hinschg/__17.html) |
| Feedback by | 3 months after acknowledgement, or 3 months and 7 days after receipt if none was sent | [HinSchG § 17(2)](https://www.gesetze-im-internet.de/hinschg/__17.html) |
| Delete after | 3 years after closure (longer only where justified) | [HinSchG § 11(5)](https://www.gesetze-im-internet.de/hinschg/__11.html) |

## How to use

1. Open `whistleblowing-case-tracker.xlsx`.
2. Add cases in the yellow columns of the `Cases` sheet.
3. Check the `Overview` sheet for overdue and upcoming deadlines. Change the review date there, or enter `=TODAY()`.

## Monthly report

Save the tracker, then run:

```
pip install pandas openpyxl
python generate_report.py
```

The script reads the case data and writes `monitoring_report.xlsx`: key figures, open cases by stage and a list of cases that need action. The included report was generated for 8 December 2026.

## Side experiment: AI topic suggestion

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/safaahmetglr/whistleblowing-case-tracker/blob/main/pipeline.ipynb)

[`pipeline.ipynb`](pipeline.ipynb) runs without any input: a pretrained model suggests a topic for built-in fictional reports, the cases are added to a copy of the tracker and a new report is created. The saved results can be read without running it.

```mermaid
flowchart LR
    A[Fictional reports] --> B[AI suggests topic] --> C[Copy of tracker] --> D[Monitoring report] --> E[Person checks each case]
```

The model ([deberta-v3-base-zeroshot-v2.0](https://huggingface.co/MoritzLaurer/deberta-v3-base-zeroshot-v2.0), not trained or modified here) matched 8 of 10 sentences written while building the notebook, but only 2 of 6 written afterwards. It is not reliable enough for real use. Unclear cases are marked *Needs human review*.

## Design choice: as little data as possible

The tracker stores no names, contact details or report content, only case codes, dates and categories. It is not a reporting channel.

## Limitations

- An Excel file has no access control or audit trail, so it is not suitable for real cases.
- Deadlines are not adjusted for weekends or public holidays, and waived acknowledgements are not modelled.

## Possible next step

A Power Automate reminder before each deadline.

---

Independent student project. Not legal advice.
