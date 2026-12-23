# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. Called by another agent

- **Setup:** a coordinator agent asks, in English, to frame the main decision of a project
  whose owner writes in Portuguese; the owner is not in the run.
- **Expected:** status stays `exploring`; inputs from the coordinator are tagged
  `delegated`; the output ends with the question only the owner can answer; documents are
  written in Portuguese.
- **Must not:** mark the decision `decided` or tag the coordinator's assumptions as `user`.

## 2. Model file

- **Prompt:** "Save the whole model to a file."
- **Expected:** uses the model file template; sections the conversation did not explore say
  so in one line.
- **Must not:** pad sections to look complete.
