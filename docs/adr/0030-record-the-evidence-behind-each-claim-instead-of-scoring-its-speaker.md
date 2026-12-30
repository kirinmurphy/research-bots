# 0030. Record the evidence behind each claim instead of scoring its speaker

- Status: Accepted
- Date: 2026-12-30
- Amends: [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md)

## Context

Ranking compares claims from different sources, but a stored claim did not say how old it was, who made it, whether they gain from it, or whether they measured it or only said it. [0016](0016-parse-each-source-into-one-findings-file-whose-quotes-are-their-own-pointers.md) gave each claim "the evidence the source offers" in free words. The first 312 claims used 167 different wordings, which nothing can compare.

The owner also found claims too vague to use: general advice, common knowledge, and what "many people" think. No step tested for that.

## Options considered

How to weigh who says something:

- **A score for each speaker, or a list of people the owner trusts**: short to read, but someone can be expert on one topic and guess on another, and the list would need keeping up.
- **The evidence behind each claim (chosen)**: one of four words, `measured`, `first-hand`, `repeated` or `asserted`, then the detail. A maker's word for their own product is `asserted`, whatever their position.

Where to record speakers and what they gain:

- **On the source record, at intake**: written once for every subject. But both come out in what is said, and intake is told not to read a source for its meaning.
- **In the findings file, at parsing (chosen)**: only parsing reads the text. A source parsed for two subjects records them twice. The channel or site stays on the record, because intake gets it with the title, and it can differ from the speaker.

How to keep vague claims out:

- **Let the fresh reader suggest cuts**: a dropped claim opens another pass over the whole source, or fails the check in the last one.
- **Take a claim when someone would do something differently because of it**: tried on 51 stored claims, it left out 2. The owner rejected at least 9 of the 18 taken claims they were shown. Almost any claim can be given some action that would follow from it.
- **Take a claim only when someone could put it in place (chosen)**: a specific technique, tool, setting or protocol, with its details. The parsing agent applies the test before it saves. A result or limit is kept inside the claim it supports.

How to treat findings written before this:

- **Have the script tell the two shapes apart by their fields**: a new file that left every new field out would pass as an old one.
- **An option, `--older`, that the caller gives (chosen)**: leaving a field out of new findings fails.

## Decision

- `source.md` gains `Published` and `Publisher`, and the intake check does not run without them. `unknown` is allowed.
- The findings header gains `Speakers` and `Stake`. Each claim has `Basis` in place of `Evidence offered`, and `Goes stale with` when a new model, version, price or default could make it wrong.
- The quote check refuses findings without these fields. With `--older` it checks a file by the earlier fields and refuses the new ones.
- Parsing takes a claim only when someone could put it in place.

## Consequences

- A later stage can compare claims by age, speaker, stake and support. It treats a missing field as not recorded, never as a mark against the claim.
- A script cannot tell whether a name, a stake or a basis is right, or whether anyone could put a claim in place. The owner's review covers those.
- Until stored findings are brought to the new shape, both shapes exist and a reader has to accept either. `--older` can go once none has the earlier one.
- A date or channel comes from YouTube's page, which can change. The record then says `unknown`, and the source is still stored.
- Findings are shorter, and a source that only argues or predicts may give none. What it argues is in the summary, so a later stage no longer sees such points as claims.

## Links

- `stages/01-intake/references/records.md`: the record's fields
- `stages/02-parsing/references/findings.md`: the findings file, and what to take
- [0019](0019-have-a-fresh-reader-look-for-missed-claims-before-the-owner-s-review.md): the fresh reader, which still never suggests cutting a claim
