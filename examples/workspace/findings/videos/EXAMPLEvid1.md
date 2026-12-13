# Video EXAMPLEvid1

Source: https://www.youtube.com/watch?v=EXAMPLEvid1
Extracted: 2026-12-11 by extractor via claude (sonnet)
Transcript: sources/transcript_EXAMPLEvid1.txt (not in Git)
Inbox: added

## Summary

An invented example video. The speaker argues that a small team already running Postgres can use a jobs table instead of a message broker until polling load grows, and that every job should be idempotent.

## Claims

- **Claim:** A Postgres jobs table with row locks is enough for a small team that already runs Postgres.
  Quote: "if you already run Postgres, a jobs table with row locks will carry you a long way."
  Kind: opinion
  Status: unverified

- **Claim:** Polling a jobs table hurts the database past a few hundred jobs per second.
  Quote: "Past a few hundred jobs a second, polling the table starts to hurt the database."
  Kind: fact
  Status: unverified

- **Claim:** Every queue delivers some jobs more than once, so jobs must be idempotent.
  Quote: "make every job idempotent, because every queue delivers some jobs twice."
  Kind: recommendation
  Status: unverified

## Open questions

- Where exactly does the polling limit sit for a given database size? The video gives no measurement.

## Candidate topics

- Postgres as a job queue — at what load does a jobs table need to be replaced by a broker?
- Idempotent jobs — which patterns make retried jobs safe to run twice?

## Quote check

3 of 3 quotes found in the transcript (ignoring case and punctuation). This shows the video said it, not that it is true.
