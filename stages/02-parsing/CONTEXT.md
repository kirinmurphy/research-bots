# Stage 02: Parsing

You read one source that intake stored and write one findings file about it: a short summary, the claims the source makes, and the questions it leaves open. Each claim carries the exact words that make it. You do not judge whether a claim is true; that is a later stage.

## Inputs

| Input | Kind | Where |
| --- | --- | --- |
| Which source to parse | Working: given by the owner | The request |
| Subject folder | Setting | `setup/AGENTS.md` (Find the subject folder) |
| What the subject covers and what to skip | Setting | `<subject folder>/subject.md`: `## What it covers` and `## What to skip` |
| Sources that may be parsed | Working | `<storage>/01-intake/INDEX.md` |
| The source's record, check result and stored text | Working | `<storage>/01-intake/sources/<id>/`: `source.md`, `check.md` and the file on its `File` line |
| Copies intake has not passed, when the folder exists | Working | `<storage>/01-intake/failed/` |
| What other subjects have parsed, only for "all the new ones" | Working | `02-parsing/INDEX.md` in every other subject folder |
| Earlier findings | Working | `<subject folder>/02-parsing/INDEX.md` and `<subject folder>/02-parsing/findings/` |
| What the findings file, check file and index look like; what to take and how to quote | Reference | `stages/02-parsing/references/findings.md` |
| How to reread a claim before saving it | Reference, step 5 and Coverage check | `stages/02-parsing/references/reread.md` |
| Earlier check files | Working | `check*.md` and `recheck*.md` beside the findings they check |
| How to start a fresh reader | Reference, step 7 | `stages/_shared/fresh-reader.md` |
| What the fresh reader does | Reference, only when you are the fresh reader | `stages/02-parsing/references/coverage-check.md` |
| The review page | Reference, step 9 | `stages/_shared/review-page.md` |
| What to do in unusual cases | Reference, when a step sends you there | `stages/02-parsing/references/cases.md` |

## Process

In every run:

- Only read `<storage>/01-intake/` and `<subject folder>/subject.md`.
- Write only inside `<subject folder>/02-parsing/`, except for the review page, a draft of the next source and the temporary copy a correction uses.
- Never change or delete an earlier run's findings file, unless the owner asks you to correct, check or finish it.
- End every report with the line under "Copies that could not be parsed", even when you stop at an earlier step.

1. **Find the subject folder** by following `setup/AGENTS.md` (Find the subject folder). Call it `<subject folder>`, and the folder that holds it `<storage>`. Read `## What it covers` and `## What to skip` in its `subject.md`; the owner's priorities there are for ranking and do not change what you take.
2. **Choose the source** from its row in `<storage>/01-intake/INDEX.md`. When there is no row, or several, follow "Choosing the source" in `references/cases.md`.
3. **Look for findings already there** in `<subject folder>/02-parsing/findings/<id>/`. If there are any, follow "Findings already there" in `references/cases.md`.
4. **Read the source.** Open `sources/<id>/source.md`, then `check.md` if there is one, then the whole stored file named on the record's `File` line; for a web page that is `page.md`, never `page.html`. Follow "What the stored text lost" in `references/findings.md`. If the file is missing, is not `.md` or `.txt`, or holds no claim to take, follow "When a file cannot be used" in `references/cases.md`.
5. **Write the findings file** `<subject folder>/02-parsing/findings/<id>/findings.md`, as `references/findings.md` shows. Before saving, follow `references/reread.md`. When parsing again, name it as "Parsing a source again" in `references/cases.md` says.
6. **Check the quotes:**

   ```bash
   python3 -I stages/02-parsing/quote-check/check_quotes.py <findings file> <storage>/01-intake/sources/<id>/<stored file>
   ```

   On exit code 1, correct the file as "When a quote fails" in `references/cases.md` says, and run it again until it passes. On exit code 2 the check did not run: correct the command or the file its message names, not the findings.
7. **Check for missed claims** with a fresh reader, as Coverage check below says, until its loop ends.
8. **Add or update the row** in `<subject folder>/02-parsing/INDEX.md`, only once the quote check passes and the loop has ended, whatever its verdict:

   ```bash
   python3 -I stages/02-parsing/index/update_index.py <findings file>
   ```

   Add `--replace` only when this run wrote or finished a newer file than the one the row names, or the owner asks to point the row elsewhere. Never add it for a correction or for the owner's review. On exit code 1 it left the row alone: give the owner its message, and edit `INDEX.md` yourself only to remove a row they tell you to. On exit code 2 it did not run: correct what its message names.
9. **Build the review page,** as `stages/_shared/review-page.md` says, then **report**:
   - the findings path, the number of claims and the quote check's last line;
   - the check file's path and first line, the number of passes, each reader's model and how it was started, and how many claims were added, claims corrected and suggestions turned down;
   - which of several copies was read, and anything the stored text seemed to be missing;
   - the review page's path.

   Ask them to review it as `## Check` says.

When the owner asks for corrections, make them in a temporary copy of the findings file under review, kept outside the storage folder, and do step 6 on the copy. Once it passes, put it in place of that file, delete the copy, and do step 8 again. Step 7 runs again only when they ask for a coverage check.

## Several sources at once

When the owner names several sources, parse only those. For "all the new ones", follow that section of `references/cases.md`. Before parsing the first, say how many there are and that each can take up to three fresh readers, then go on without waiting.

Do steps 2 to 8 for one source at a time, finishing each before the next, so a run that stops leaves whole results. While a fresh reader works, you may draft the next source's findings outside the storage folder. A source that cannot be parsed or needs the owner's answer waits; go on.

Then build the review page and report, each once: a table row per named source, with its findings path, number of claims and check verdict, or why it was not parsed. Under it, by source, put the rest step 9 asks for, and every question for the owner.

When the owner also asked what to explore, ask nothing now: go on to `stages/03-ranking/CONTEXT.md`, and report once, as its "With intake or parsing in the same request" says. If this stage is the first of that request, that section comes before anything is parsed.

## Coverage check

**If the prompt names this check, a source and a pass, you are the fresh reader:** follow `references/coverage-check.md` and nothing below.

**If the owner asks to check findings already there,** follow "Checking findings already there" in `references/cases.md`, which leads back here.

**If you are the parsing agent,** run this loop once the quote check passes. `update_check.py` below is short for `python3 -I stages/02-parsing/coverage-check/update_check.py`. On exit code 1 it changed nothing: fix what it names and run it again.

1. **Create the check file,** which opens pass 1: `update_check.py start <findings file>`. It prints its path and the fresh reader's prompt.
2. **Start a fresh reader** with that prompt, as `stages/_shared/fresh-reader.md` says. If no pass could run, end the loop with `update_check.py no-reader <check file>`.
3. **Answer every suggestion** once the reader's section is there. Judge each one against the source and "What to take" in `references/findings.md`, and change the findings as you decide:
   - **A missed claim:** add it with the next new number after following `references/reread.md`, or turn it down with a reason. Being less significant than the claims already taken is a reason; how many claims there are never is.
   - **An unsupported claim:** narrow it to what its quote says, add a quote, drop it, or turn the suggestion down with a reason.
4. **Run the quote check again** if the findings changed, and correct the file until it passes.
5. **Record the outcomes,** one per suggestion in the reader's order, worded as "The check file" in `references/findings.md` lists them: `update_check.py answer <check file> "<outcome>" "<outcome>"`.
6. **Go on or stop:** `update_check.py next <check file>`. It opens the next pass and prints its prompt, for a new reader in step 2, or ends the loop and prints the verdict:

   | This pass | Then |
   | --- | --- |
   | Changed nothing in the findings | `pass` |
   | Changed the findings, and it was pass 1 or 2 | The next pass |
   | Was pass 3, and only narrowed claims or added quotes | `pass: no reader has read pass 3's corrections to claims <n>` |
   | Was pass 3, and added or dropped a claim | `fail: the last allowed pass still added or dropped a claim` |

## Copies that could not be parsed

Once everything else is done, list the folders in `<storage>/01-intake/failed/` and end the report with one line naming each of them. For example:

```text
2 stored copies could not be parsed because intake has not passed them: web-2026-12-18-example, yt-INVENTEDvid
```

With none there, leave the line out.

## Outputs

All in the storage folder, never in this repository:

```text
<subject folder>/02-parsing/
  INDEX.md                           one row per parsed source         -> read by later stages
  findings/<source id>/
    findings.md                      the first findings for that source
    check.md                         what the fresh readers raised in findings.md, and each answer
    findings-<YYYY-MM-DD>.md         only when the source is parsed again
    check-<YYYY-MM-DD>.md            the same check of those dated findings
    recheck-<YYYY-MM-DD>.md          only when the owner asks to check the same findings again
```

## Check

The owner reads each claim beside its quote and confirms that the quote supports it and it is worth keeping. The quote check in step 6 cannot judge either: it shows only that the source says the words. They read the check file beside the claims, starting with the suggestions turned down and why. A first line starting with `fail` does not stop the review: it means the list of claims may be incomplete, and the owner may ask for another coverage check.

Ranking may use a findings file as soon as its index row exists. The owner's review can come before or after, and only a rejection takes the file out of use. When the index script leaves the row alone because it names another file, say so: ranking does not read the file they reviewed.

After recording any of these, build the review page again.

| Result | What it means |
| --- | --- |
| The owner accepts the findings | Nothing changes, unless its row is marked ` (rejected)`: then do step 8 with `--accept` |
| The owner asks for corrections | Make them as Process says; the row stays, since its quotes still pass |
| The owner rejects the findings | Do step 8 with `--reject`, which marks the row so that ranking skips it. Then ask whether to parse the source again, and change nothing else until they answer |

## Find findings

Read `<subject folder>/02-parsing/INDEX.md` and answer from it. Open a findings file only when the question needs it. Look in `<subject folder>/02-parsing/findings/<id>/` too, and say when a file there is newer than the one the row names, or when there are files and no row, as "Findings already there" in `references/cases.md` describes. Older findings files beside the one the row names are earlier parses; a `check` or `recheck` file is a coverage check, and its `Findings` line names the file it checked. When the newest check of the file the row names starts with `fail: pass`, say that a check of it stopped partway, so its claims and the row's count may be out of step. When a source has other copies in intake's index, say whether each has findings. End with the line under "Copies that could not be parsed".
