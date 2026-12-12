# blocker_tracker

A blocker log kept in a CSV file, plus a Python script that reads it and tells me which open impediments have gone past their SLA. I made it for Scrum Master intern roles, to practise one job I find hard to explain in an interview: keeping track of impediments and knowing who to talk to at the Daily Scrum.

I have not used it with a real team. The data is made up.

## Files

* `blockers.csv` is the sample log (severity, owner, days open, SLA days, status)
* `blocker_check.py` reads the log and prints what to raise or chase first
* `test_blocker_check.py` has a few small tests
* `weekly_update_template.md` is the format I would use to update stakeholders
* `sample_output.txt` is what the script printed on the sample file

## How to run

```
python3 blocker_check.py blockers.csv
```

With no file name it reads `blockers.csv`. Tests:

```
python3 test_blocker_check.py
```

Only Python 3 is needed.

## What it does

* Skips resolved items
* Marks an item OVERDUE when days open is more than its SLA days
* Sorts the list: overdue first, then High before Medium before Low, then longest open
* Shows who is holding the most open items
* Prints a short list of what to raise at the Daily Scrum, including any item with no owner
* Adds one or two observations at the end

## What the sample output says

Two of the open impediments (BLK01 and BLK06) are both Environment problems owned by DevOps. One would be bad luck, but two starts to look like a pattern, so it is a good thing to bring to the Retrospective.

BLK05 has been waiting on design sign off for 6 days against an SLA of 5. That is outside the team's hands, so it may need the Product Owner to push it.

## What I learned from building it

* A log does not remove blockers. The script only gives me a list. The Scrum Master part is going and talking to the owner, and helping them get it removed, not fixing it myself.
* Blockers cluster. Looking at the sample data by category made the Environment pattern obvious, which I would not have noticed reading them one by one.
* A blocker with no owner is the dangerous kind because nobody will chase it. That is why BLK08 gets its own line in the chase list.
* SLA numbers are something the team agrees, not a rule. I picked mine, and a real team would need to talk about what is reasonable.

## Limitation

Days open is typed in by hand in the CSV, so it goes stale the moment nobody updates it. The log is only as good as the person keeping it current.

## Future improvement

Store the date each impediment was raised and let the script work out days open itself, counting only working days.

## Other things

* BLK07 has "two" in the days column on purpose. I wanted to see the script skip a bad row and warn instead of crashing.
* All the SLA numbers and names are made up.
* The script only prints text. It does not message anyone.
