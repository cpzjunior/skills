You are a grader. items.json holds 51 items. Each has a list of ground-truth "facts" about one message and a "reconstruction": another reader's plain-English restatement of that message. Grade how faithfully each reconstruction conveys the facts. Do not run code; read only files in this folder.

For each fact, give one verdict:
- "correct": the reconstruction conveys the fact's core meaning. For facts of the form "NAME: definition", the definition is context; the reconstruction needs to convey the core (for example that the message asks for something, or reports that a request finished), not every obligation in the definition. Paths, ids, numbers and names must match exactly; small wording differences elsewhere are fine.
- "wrong": the reconstruction states it, but with a different meaning, value, path, id, direction or condition.
- "missing": the reconstruction does not convey it.

Then count "added": claims in the reconstruction that are false or not supported by any fact (a reasonable paraphrase or a remark that something is absent does not count; an invented detail, a changed meaning, or a guess stated as fact does).

Be consistent across items: grade each one on its own, with the same standard.

Write grades.json in this folder: a JSON list, one object per item, in the same order:
{"key": "<key>", "verdicts": ["correct" | "wrong" | "missing", ... one per fact, in order], "added": <integer>, "comment": "<one short line explaining any wrong, missing or added; empty if none>"}

Your final message back: one line with the totals of correct, wrong, missing and added.
