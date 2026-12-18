# Second Look · A two-minute walkthrough

**Problem 1 · Coaching without a conversation**  
[Design, assumptions and AI disclosure](README.md) · [Source](app.py) · [Tests](test_app.py)

## 1 / Coach · Choose a habit
Open the coach link and select **Check the denominator**. Click **Assign practice**.

| First case | New case |
|---|---|
| Waiting | Waiting |

The coach has set the goal. The system controls the examples and feedback. There is no message box.

## 2 / Learner · Make an initial call

Open the learner link. If it was already open, click **Check again**.

> Complaints doubled from 8 to 16 after a release. Orders rose from 100 to 400. What would you report?

Choose **Quality got worse** and click **Check answer**. This intentionally demonstrates a mistake. The first result is now locked.

## 3 / Learner · Try the same idea elsewhere

The system reveals that 8 in 100 orders is 8%, whereas 16 in 400 is only 4%. It asks whether the count rose because the group grew.

> Last month 18 of 60 members finished a book. This month 24 of 120 did. What belongs in the monthly review?

Choose **Completion fell by 10 percentage points** and click **Finish practice**. The explanation compares 30% with 20%. A higher number of readers finished, but the completion rate fell. The learner is invited to explain this in their own words, privately.

## 4 / Coach · Decide what comes next

Click **Refresh progress** on the coach tab.

| First case | New case |
|---|---|
| Try again | Correct |

The suggested follow-up is a fresh case tomorrow. This result shows a correct second decision after feedback. It cannot show whether the habit will last. The next useful test would remove the hint.

**Try another path.** Restart the demo and choose *Question a cause*. The learner now has to separate the effects of a help page and a sale, then apply the same reasoning to a bus route during school holidays.

Written walkthrough generated and checked against the local test flow by OpenAI Codex.
