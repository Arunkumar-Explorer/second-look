# Second Look
### Coaching without a conversation

Can someone spot the same reasoning trap when the subject changes? A coach selects a habit. The learner makes a decision, sees a worked example, and tries again in a new context. The coach sees the outcome of each attempt without seeing the learner’s choice.

**[Walk through a complete session](WALKTHROUGH.md)** · [Implementation](app.py) · [Checks](test_app.py)

## Run locally

Download the repository as a ZIP, extract it and run `python app.py` with Python 3.10 or newer. No packages or accounts are needed. The terminal prints two links. Open the coach and learner links in separate tabs on the same computer. To reset, stop the server with Ctrl+C and run it again.

## Design decisions

- **Preserve intent.** A coach picks one of two habits. The system pairs it with two scenarios, a feedback rule and a next step. A free-text box would let a coach give away the answer or address the learner directly.
- **Make the first choice count.** Feedback appears only after the first decision. The second problem uses different numbers or a different setting. Refreshing the page cannot create another attempt.
- **Limit what crosses roles.** Both roles use separate random links. The coach gets progress and correctness, never the exact selection. Fixed responses rule out free-form messages. No model, tracking service or database receives the session.

## Assumptions and limits

One facilitator distributes the two tabs locally to a trusted pair. The role links grant access to their respective views. This is a local demonstration, without remote accounts, durable records or an identity check. A learner may guess. The second case follows a hint, so a correct answer is only an early signal.

## What to measure next

Offer an unseen case 48 hours later without a hint. Compare the share of learners solving it against a group given the same first case but no worked example. Randomize which scenario comes first and report dropouts separately. Before a pilot, add authenticated invitations and a larger bank of equivalent tasks.

## Working material and AI disclosure

OpenAI Codex generated the design, Python and CSS implementation, tests, and written walkthrough with the applicant’s authorization. Codex ran the tests. The exercise itself uses predefined examples, with no runtime AI. This is an AI-assisted prototype, with no claim of independent implementation or validation with real users.

Run `python -B -m unittest -v` to reproduce four passing checks. They cover role isolation, rejection of invalid messages, all 18 combinations of track and answers, and a local HTTP session with a stale submission. The checks verify behavior, not learning outcomes.
