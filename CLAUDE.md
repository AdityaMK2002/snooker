# Snooker rules

## Roles
- Claude writes the code and runs git, and only when asked.
- The owner approves every commit, push and merge.

## Workflow
- Never code on `main`. One branch per task, named like `wake-word`.
- Before coding, write a short RFC in `docs/rfcs/<branch>/01-<task>.md`
  from `docs/rfcs/TEMPLATE.md`, and get it approved.
- Skip the RFC only for typos, renames and README edits.
- Commit messages are `area: what changed`. Areas: `sim`, `viewer`, `docs`, `tests`, `repo`.
- Before a commit, run the tests and check the diff.
- Merge through a pull request with squash, after Claude summarises its review.
- Never force-push `main`.

## Code
- Python 3.11 or newer. Use `.venv`.
- Add every installed package to `requirements.txt`.
- One job per folder and file. Keep functions small.
- `snake_case` for files, functions and variables, `PascalCase` for classes,
  `UPPER_CASE` for constants.
- Name fixed values instead of repeating numbers.
- Comment only when the reason isn't obvious.
- Write small tests for logic.
- Write everything fresh. Don't copy code from earlier projects.

## Privacy and secrets
- Keys go in `.env`, which is never committed. List their names in `.env.example`.
- Never commit personal recordings, images, data or model weights.
- Say clearly when a feature sends data to an outside service.
