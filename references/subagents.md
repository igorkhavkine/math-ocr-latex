# Subagent roles and model assignment

The page loop and the other stages delegate work to subagents, named by
**role**. The project's TODO set (§4) holds the role table, the binding of
each role to a model in the user's harness, and the per-role instructions;
the prompts live in `prompts/`. This file is for initialization: choosing
the models.

## Roles

| Role | Task | Needs |
|---|---|---|
| `@drafter` | draft page(s) from the OCR block list, mark dropouts | careful long-form LaTeX writing, tool use; **no vision** (it must not see the scan) |
| `@checker` | verify the draft on the scan, fix same-page problems, escalate | vision (reading small math on crops), judgment, editing |
| `@rereader` | independent transcription of a page from the scan alone | vision, a complete whole-page output; ideally a different model family from `@checker` |
| `@contexter` | check the page against the document so far and `kb/`, fix, update `kb/` | judgment over long context, editing; vision only to verify |
| `@builder` | run `scripts/build_summary.py`, return its output | tool use only |
| `@reviewer` | fresh whole-part consistency review (Stage 6) | the strongest reasoning available, long context |
| `@bibber` | bibliography pages → BibTeX (optional) | vision, careful structured output |
| `@helper` | searches, chores (optional) | whatever the chore needs |

## Reference assignments (from a completed project)

Two assignments that worked through a book-length transcription, given as
a guide to the skill level each role needs. Effort levels are the
provider's reasoning-effort settings where it has them.

Assignment 1 (Anthropic models):

| Role | Model |
|---|---|
| `@drafter` | Sonnet |
| `@checker` | Sonnet |
| `@rereader` | Sonnet |
| `@builder` | Haiku |
| `@reviewer` | Opus |
| `@bibber`, `@helper` | the session's default model |

Assignment 2 (other models):

| Role | Model |
|---|---|
| `@drafter` | DeepSeek, effort high |
| `@checker` | DeepSeek, effort xhigh (the strongest setting: dropout triage needs it) |
| `@rereader` | Kimi, effort high (vision, completed whole-page outputs, a different family from the checker) |
| `@builder` | Qwen Coder |
| `@reviewer` | GLM (text-only, a different family from the page-level roles) |
| `@bibber` | DeepSeek, effort high |
| `@helper` | DeepSeek, effort low |

`@contexter` was introduced after these projects: give it at least the
`@checker` level of reasoning; vision is needed only for verification.

Lessons from those assignments:

- The independence of the checks comes from the **inputs** (block list vs
  scan vs scan without OCR), not from the model: drafter and checker may
  share a model.
- Some models can't read images at all, or see the layout but can't
  transcribe it; some stall on long outputs (a whole page of LaTeX, a
  chapter review). A role that returns empty is re-issued with another
  model, and the failure is recorded in the project's §4 harness notes.
- A provider may accept only certain effort values per model, and may
  limit the number of parallel requests (waiting sessions count). The page
  loop is sequential anyway; keep it that way.

## Choosing at initialization

1. **Default to Anthropic models** (assignment 1), if the harness offers
   them.
2. Otherwise, find out which models the harness offers (ask the user, or
   read the harness configuration they point to) and **suggest** an
   assignment by analogy with the tables above, from generally available
   information about the models (vision support, reasoning strength, output
   length). Ask the user to confirm it.
3. **Offer** a calibration test, but don't run one unless the user wants
   it: each candidate model gets its role's task on one representative
   page (read a crop and transcribe a display for vision roles, draft a full
   page for `@drafter`/`@rereader`, run one command for `@builder`); record
   the results in §4 harness notes.
4. Record the assignment, how a role is bound to a model in this harness
   (model names or aliases, effort syntax), and any harness limits in §4 of
   the TODO set. Only harness-specific details go there; changing an
   assignment later is the user's decision.
