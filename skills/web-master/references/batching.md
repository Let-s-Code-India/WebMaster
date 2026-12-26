> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

# Working in batches

Any long job (a website, a video, many images, tests, a Kaggle run) can be cut off by a time limit, a lost connection or a full context. Work so that stopping loses at most one small piece.

## The loop

1. Before starting, check for earlier work: `scripts/checkpoint.py status`. If a list exists, continue at NEXT and do not redo finished steps.
2. Otherwise split the job into pieces that each take a few minutes and leave a file behind, then record them with `scripts/checkpoint.py init`.
3. Finish one piece, check it, mark it `done` with the file path in the note. Then start the next.
4. After each piece tell the person in one line what is finished and what remains.
5. If a piece fails, mark it `fail` with the reason, and after three tries change the approach.

## Pieces by job

| Job | One piece |
|---|---|
| Website | one page or section that runs |
| Images | a small group, for example four |
| Video | one part of about 5 seconds, using `scripts/video_batch.py` with `--time-limit` |
| Voice-over | one paragraph per audio file |
| Tests | one test file or screen size |

## Limits to be honest about

- Nothing restarts by itself. After a stop the person says "continue", and you begin with `status`.
- Saved progress survives only while its folder does. In a temporary sandbox, hand finished files to the person as you go.
- On Kaggle, make each run finish well inside the session limit. A video run saves its parts; pass `--resume-from NAME/slug` to `scripts/kaggle_job.py` so the next run reuses them. If the failed run saved no output, those parts must be rendered again.
