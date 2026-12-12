# blocker_check.py
# Reads my blocker log and shows which open impediments are past their SLA.
# Idea is to run it before the Daily Scrum so I know who to talk to.
#   python3 blocker_check.py blockers.csv

import csv
import sys

# lower number = more urgent
SEVERITY_RANK = {"High": 0, "Medium": 1, "Low": 2}

NEEDED_COLUMNS = ["id", "title", "category", "severity", "owner",
                  "days_open", "sla_days", "status"]


def parse_rows(rows):
    items = []
    warnings = []
    for row in rows:
        if row["status"].strip().lower() == "resolved":
            continue
        try:
            days = int(row["days_open"])
            sla = int(row["sla_days"])
        except ValueError:
            # one bad row should not stop the whole report
            warnings.append(row["id"] + ": days_open or sla_days is not a number, skipped")
            continue
        owner = row["owner"].strip()
        if owner == "":
            owner = "nobody yet"
        items.append({
            "id": row["id"].strip(),
            "title": row["title"].strip(),
            "category": row["category"].strip(),
            "severity": row["severity"].strip(),
            "owner": owner,
            "days_open": days,
            "sla_days": sla,
            "status": row["status"].strip(),
            "overdue": days > sla,
        })
    return items, warnings


def sort_items(items):
    # sorts in python are stable so I go from least to most important
    items.sort(key=lambda i: i["days_open"], reverse=True)
    items.sort(key=lambda i: SEVERITY_RANK.get(i["severity"], 3))
    items.sort(key=lambda i: 0 if i["overdue"] else 1)
    return items


def load_blockers(path):
    with open(path, newline="", encoding="utf8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in NEEDED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            print("These columns are missing:", ", ".join(missing))
            sys.exit(1)
        return parse_rows(list(reader))


def owner_counts(items):
    counts = {}
    for item in items:
        counts[item["owner"]] = counts.get(item["owner"], 0) + 1
    return sorted(counts.items(), key=lambda pair: pair[1], reverse=True)


def observations(items):
    notes = []

    # same category showing up again and again
    by_category = {}
    for i in items:
        by_category.setdefault(i["category"], []).append(i["id"])
    for category, ids in by_category.items():
        if len(ids) >= 2:
            notes.append(category + " has " + str(len(ids)) + " open impediments ("
                         + ", ".join(ids) + "). One is bad luck, two starts to look like a pattern "
                         "and could go to the Retrospective.")

    # waiting on someone outside the team for too long
    for i in items:
        if i["status"].lower() == "waiting" and i["overdue"]:
            notes.append(i["id"] + " has been waiting on " + i["owner"] + " for "
                         + str(i["days_open"]) + " days, SLA is " + str(i["sla_days"])
                         + ". Maybe the Product Owner can help push it.")
    return notes


def main():
    path = "blockers.csv"
    if len(sys.argv) > 1:
        path = sys.argv[1]

    items, warnings = load_blockers(path)
    items = sort_items(items)
    overdue = [i for i in items if i["overdue"]]

    print("Open impediments: " + str(len(items)) + ", past SLA: " + str(len(overdue)))
    print("")

    for i in items:
        flag = "OVERDUE" if i["overdue"] else "       "
        print(i["id"] + "  " + i["severity"].ljust(6) + "  " + flag + "  " + i["title"])
        print("       " + i["owner"] + ", " + str(i["days_open"]) + " days open, SLA "
              + str(i["sla_days"]) + ", status " + i["status"])

    print("")
    print("Who has the most open items:")
    for owner, count in owner_counts(items):
        print("  " + owner + ": " + str(count))

    print("")
    print("Raise at the Daily Scrum or chase today:")
    for i in overdue:
        print("  Ask " + i["owner"] + " for an update on " + i["id"] + " (" + i["title"] + ")")
    for i in items:
        if i["owner"] == "nobody yet":
            print("  Find an owner for " + i["id"] + " (" + i["title"] + ")")

    notes = observations(items)
    if notes:
        print("")
        print("Observations:")
        for n in notes:
            print("  " + n)

    if warnings:
        print("")
        for w in warnings:
            print("Warning: " + w)


if __name__ == "__main__":
    main()
