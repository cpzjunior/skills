# Benchmark results: prose, controlled vocabulary and AAP

Date: 2026-12-23. Dictionary version 1. Reproduce the size table with `python bench/bench.py`
and the interpretation totals with `python bench/score.py`.

## Messages

- **Synthetic:** the six hand-written cases in `bench.py` (review, test, refuse, status).
- **Real:** the 17 messages two agents exchanged while designing a solution with the
  decision-architecture and lean-solution-architecture skills (`real_run.json`). The AAP
  form is what was sent. The prose form was written afterwards to say the same thing in
  plain English, so it is cleaner than prose agents write on their own.
- **Formats:** prose; verbose JSON; controlled vocabulary (the dictionary's English names
  on one line, `bench.py --glossary`); AAP wire form.

## Size

Tokens are **estimated** (characters / 4). `tiktoken` could not download its encoding in
this environment, and no Claude tokenizer runs offline. Real tokenizers usually split JSON
punctuation into more tokens than characters / 4 suggests, so the estimate probably
flatters the two JSON forms. Run `bench.py` with `tiktoken` installed for real counts.

| Messages | Prose | Verbose JSON | Vocabulary | AAP | Vocabulary / prose | AAP / prose |
|---|---:|---:|---:|---:|---:|---:|
| Synthetic (6) | 143 | 189 | 92 | 104 | 64% | 73% |
| Real (17) | 1,299 | 1,718 | 1,392 | 1,467 | 107% | 113% |
| All (23) | 1,442 | 1,907 | 1,484 | 1,571 | 103% | 109% |

In the real run, AAP was larger than the prose it replaced. Of its 5,869 characters, 42%
were free-text notes and about 34% were file paths, which no format shortens. The numeric
codes save little on what is left, and the JSON keys and quotes cost more than they save. The
controlled vocabulary was smaller than AAP on every message.

Each reader also carries a fixed cost: an agent reading AAP without the CLI needs
`dictionary.json` and `spec.md` (14,091 characters, about 3,500 tokens), and the
vocabulary needs its glossary (3,988 characters, about 1,000 tokens).

## Interpretation round

Method: three fresh subagents, one per format, each received the 17 real messages in that
format only, in conversation order, with the reference files of its format (none for
prose; dictionary and spec for AAP; the glossary for the vocabulary). Each restated every
message in plain English and listed what it was unsure of. A fourth subagent, which did
not know the formats, graded the 51 restatements against 107 ground-truth facts taken from
the verbose messages. Same model for all four. Data in `interpretation/`.

| Format | Facts correct | Wrong | Missing | Added (raw) | Real misreadings | Messages with "unsure" |
|---|---:|---:|---:|---:|---:|---:|
| Prose | 106 / 107 | 1 | 0 | 1 | 0 | 6 |
| AAP | 107 / 107 | 0 | 0 | 29 | 0 | 9 |
| Vocabulary | 107 / 107 | 0 | 0 | 0 | 0 | 8 |

"Real misreadings" removes grading artifacts, checked by hand:
- All 29 AAP "added" claims are true statements about the envelope that the ground truth
  left out: "dictionary version 1" (every message has `v:1`), "note flagged for review"
  (the spec says so) and "a reachability check" (the spec's handshake).
- The prose "wrong" fact is c4, where the prose says "not permitted" (from the REFUSE
  reason) and the note says "cannot reach". The reader followed the prose correctly.
- The prose "added" claim is a1, which quoted the prose's own words.

## Reading

1. **Accuracy did not separate the formats.** A reader of the same model read all three
   without a real misreading. This test is too easy to show a difference, because the
   prose was written carefully and the meaning of most messages sat in English notes in
   every format.
2. **Size favours AAP only on short operational messages.** It is 73% of prose on the
   synthetic cases and 113% on the real design task. The controlled vocabulary was
   smaller than AAP everywhere: 64% and 107% of prose.
3. **Structure exposes contradictions that prose hides.** The AAP and vocabulary readers
   flagged the protocol's own gaps: ANALYZE "changes nothing" while the note asks for a
   file, the REFUSE reason disagrees with the note, one target where two files change, a
   reply that points to its origin only in the note. The prose reader's doubts were about
   implicit scope ("presumably it accepts all of c7"). None of these led to a misreading
   here, but they are where a less careful reader would err.

## Against the guiding principle

AAP aims to be practical and performant for agents, and auditable and safe for humans (an
auditable neuralese). Read against both halves:

| Format | Practical and performant for agents | Auditable and safe for humans |
|---|---|---|
| Prose | No reference cost. No misreadings here, but scope stays implicit (6 messages left the reader guessing what an acceptance covered). Size is the baseline. | Readable as is. Nothing is machine-checkable: a private code or a buried instruction needs a person to spot it. |
| Controlled vocabulary | Smallest form in both sets (64% and 107% of prose). About 1,000 tokens of glossary per reader. No misreadings. | Readable without a decoder. It has no validator, canonical form or audit log yet, so a malformed or invented word is not caught. |
| AAP | Smaller than prose only on short operational messages (73%). On the real design task it was larger (113%), and its reader needs about 3,500 tokens of dictionary and spec. No misreadings. | The strongest checks: strict validation, canonical bytes, audit log, decoder in two languages. After this commit, duplicate keys and encoded free text are caught as well. People still need the decoder to read the wire form. |

Neither half favours numeric codes. In this run, the auditability came from the closed
dictionary, validation and logging, which a word-based form could keep. The size came from
paths and notes, which no format compresses. The measured cost of the numbers is
readability without the decoder, and about 2,500 more tokens of reference per reader than
the glossary.

## Limits

- Tokens are estimates, not tokenizer counts.
- One run per format, 17 messages, one model family. Readers of another model, or a
  smaller model, may differ.
- The prose was written from the AAP messages, not by agents left to themselves.
- Grading was done by a model and checked by hand only for the flagged items.
