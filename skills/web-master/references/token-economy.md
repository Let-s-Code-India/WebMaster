# Token economy

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Quality per token. Spend tokens on decisions and craft; spend scripts on arithmetic, scanning and measurement.

## Contents
1. Principles
2. Reading less
3. Writing less
4. Images and screenshots
5. Tool use patterns
6. Skills and references
7. Budget table

## 1. Principles

- Measurement is cheaper than looking: a 20-line script report replaces five screenshots.
- Read narrowly, write once, change surgically.
- Put long outputs in files and print only summaries.
- Decide once, record in a file, reuse: do not re-derive palettes, scales or stacks every turn.

## 2. Reading less

- Search before opening: `grep -rn "pattern" src | head -20`, `find . -name "*.tsx" | head`.
- Open file ranges, not whole files, when you know where to look.
- Do not re-read a file you just wrote; trust the write result and the next test run.
- Skip generated and vendor folders (`node_modules`, `dist`, `.next`).
- For large uploads or archives, list contents first and open only what the task needs.

## 3. Writing less

- Use targeted replacements for edits; rewrite whole files only for restructures.
- Generate repetitive structure with scripts or data files (for example JSON content to SVG templates), not by hand.
- One complete file per call beats many tiny edits when the file is new.
- Reuse components and design tokens; do not restate the design system in every file.

## 4. Images and screenshots

- Render at the size you need to judge, then downscale: a 0.5x contact sheet of all breakpoints is one image instead of four.
- Run `../wm-svg-and-image-pipeline/scripts/svg_fit_check.py`, `../wm-testing-and-visual-qa/scripts/viewport_shots.py` and `../wm-performance-a11y-seo/scripts/page_audit.py`; look at images only when they print CHECK/FAIL or for the final pass.
- Crop to the region under review instead of the whole page.
- Do not regenerate a whole poster set to fix one slide; render the changed item.

## 5. Tool use patterns

- Batch independent commands in one call (`a && b && c`) and print compact status lines.
- Use `--json` output of scripts and read only the fields you need.
- Background-resumable jobs: chunk and resume instead of re-running from zero.
- Cache installs and downloads; do not reinstall per iteration.

## 6. Skills and references

- Route with the matrix in `SKILL.md`; load only the specialists needed.
- Open a reference file only when its topic is on the critical path.
- Scripts are executed, not read: run `--help` once if you need the options.
- When a skill gives a template or data file (palettes, font pairings, scene template), copy and adapt it instead of generating from scratch.

## 7. Budget table (guidance, adjust to the task)

| Activity | Spend on | Avoid |
|---|---|---|
| Planning | assumptions, asset plan, design direction (short) | long essays, repeated restatements |
| Design | picking palette id, font pairing, composition notes | exploring dozens of random options |
| Build | complete files, tests, scripts | echoing code back in prose |
| QA | script reports, one contact sheet | screenshot after every edit |
| Report | verified facts, remaining risks | marketing language |
