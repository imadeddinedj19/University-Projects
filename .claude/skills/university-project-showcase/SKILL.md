---
name: university-project-showcase
description: Add a university or course project to the University-Projects GitHub portfolio in the house style. Gives it its own folder, a plain-language README that non-technical readers can follow but specialists still respect, two simple LinkedIn-ready visual cards and a LinkedIn post. Use whenever the user uploads or points to a new project (a notebook, report PDF, dataset, code) and wants it organized, described, published to GitHub, or shared on LinkedIn, even if they only say "add this project", "upload my new assignment", "write a description for this" or "make a post about it".
---

# University project showcase

The user keeps a portfolio repo (`University-Projects`) with one folder per project. Each project should look and read the same way, so a recruiter skimming the repo or a LinkedIn post sees a consistent, professional body of work. The first project, `communication-channel-purchase-analysis/`, is the reference example. When in doubt, match it. A copy of its README is in `references/example-readme.md`.

The audience is **people from the field who aren't necessarily deep specialists**: a hiring manager, an analyst on another team, a classmate. Write so they understand it on first read. Keep the real method names in a separate technical section, so a specialist can see the rigour.

## Workflow

### 1. Read the whole project before writing anything

The user often uploads files straight to the repo root through GitHub's "Add files via upload". Check `git status`/`git log` and list the root before asking where the files are.

- **Read the report in full** (PDFs over 10 pages need page ranges). The report is the source of truth for numbers and conclusions.
- **Outline the notebook/code.** List the cells, look for `Author of this part:` markers, and note the imports and every file path it reads or writes.
- **Look at the data.** Check the head, row count and how missing values are coded.
- **Find the user's own contribution.** The repo owner is Imad Eddine Djehlane. Authorship markers in notebooks or reports tell you which part was theirs. If you can't find one, ask, because "My part" is the most valuable line on the page for a recruiter.

Never invent or round a number that isn't in the report or the outputs. Wrong numbers on a public portfolio are worse than vague ones.

Only claim what the data actually contains. Check the columns before agreeing to show something. In the first project, the user asked for purchase amounts and product breakdowns, but the outcome was a single yes/no for one product. The right move was to say so and propose what the data *could* show.

Report what the advanced method actually changed, even when that's "not the headline". In the first project, multiple imputation gave the same A-vs-B answer as dropping rows. Its real value was that the raw data couldn't settle the question (overlapping bounds) and that dropping rows undercounted buyers. Keep the **contrast** (comparison between groups) separate from the **level** (each group's actual rate), because a method can leave one unchanged and shift the other. Don't let a post claim the method "changed the result" if it didn't, because a reader who opens the report will notice.

### 2. Organize the folder

```
<project-folder>/
├── README.md
├── <notebook or code>
├── <dataset>                ← if shareable
├── Project_Report.pdf       ← no spaces in file names (they break links)
├── requirements.txt         ← from the actual imports
├── .gitignore               ← generated outputs (results/, checkpoints)
└── images/                  ← the visual cards
```

- **Folder name:** kebab-case and descriptive of the question, not the course code. For example `communication-channel-purchase-analysis`, not `aba-task-1b`.
- **Move with `git mv`** so history follows the files.
- **Check paths:** confirm the code uses relative paths, so it still runs after the move. If it hard-codes paths, fix them or mention it.
- **Root index:** add one row to the table in the root `README.md` (project link, course, one-line "what it's about").

### 3. Write the project README

Follow this structure. It runs from simplest to most technical, so each reader can stop when they've had enough.

```markdown
# <The research question, phrased as a question>

*<Course name> · <University>*

## In one sentence
<What the question was and what made it hard, in everyday words.>

<the two images side by side, 45% width each>

---

## The business question
<Setup: who/what was studied, a small table of the groups or data, and the main question in bold.>

## Why this wasn't a simple "<naive approach>" job
<The 1–3 complications that make the project interesting, each as a bold heading
plus concrete numbers. This is the hook, so spend the most care here.>

## What we did
<Numbered steps. Each step says what was done AND why, in plain words. Name the
technique in bold and explain it with an intuition
(e.g. multiple imputation = "20 plausible versions of the dataset").>

## What we found
<Bullets. Lead with the answer to the question. Translate effect sizes into
something tangible ("5 vs 11 out of 100 customers") next to the technical figure
("2.3× the odds"). End with **The honest caveat:** the main limitation.>

## What this means in practice
<2–4 sentences: the decision a business or person would take, plus the general lesson.>

---

## Methods and tools (for the technical reader)
<Bullets with the proper terminology, test names, key diagnostics and the stack.>

## Files
<Table: file → what it is.> Then a "Running it" block with install and run commands.

## Team
<All names (the user's in bold), then "My part was …" with the user's specific contribution.>
```

#### Writing style

- **Plain words first, the technical term in bold, then use the term naturally.** Example: "Holding the customer profile constant (an *adjusted* comparison)". Don't remove jargon. Translate it once.
- **Use concrete numbers everywhere.** "32% vs under 10%" beats "much higher".
- **Always include the honest caveat.** Showing where your result could break reads as maturity, not weakness.
- **Keep the tone confident and direct.** No hype, no "groundbreaking", no emojis.
- **Write "we" for group work and "I" only in the "My part" line.**

### 4. Make three visual cards

Three portrait cards (1080×1350, LinkedIn's 4:5 format) that tell the story in three beats: **problem → why the shortcut fails → answer**.

1. **The hidden problem.** What makes the naive approach risky. In the reference it's the share of missing outcomes per group, as a meter list.
2. **Why the shortcut fails (or what it misses).** Make the case for the proper method with evidence, not adjectives. In the reference it's worst-case bounds that overlap (range bars), plus a before/after pair of hero numbers: observed 5.7% vs imputed 11.9%.
3. **The answer.** The main result in the most tangible form possible. In the reference it's "out of 100 customers, how many buy", as an icon array.

If a project only supports two strong beats, make two. Never pad with a weak card.

Pick each chart form by the data's job. Hero numbers, meter lists, range bars and icon arrays work best for non-technical readers. Avoid anything that needs an axis explained. Load the `dataviz` skill before building the cards and run its palette validator. The defaults are blue `#257de0` and orange `#f47230`, with gray for a control/baseline group. Keep each entity the same color on every card.

Build them as HTML and screenshot them with Playwright:

- `assets/base.css`: shared card styling (kicker, headline, subtitle, body, footer).
- `assets/examples/meter-list-card.html`, `range-bar-card.html` and `icon-array-card.html`: the reference cards, in story order 1, 2, 3. Copy them and change the text and values.
- `assets/render.js`: `node render.js 2 card1.html card2.html card3.html` writes 2× PNGs next to the HTML.

Card anatomy:
- **Kicker:** "THE HIDDEN PROBLEM" / "WHY WE COULDN'T JUST …" / "THE ANSWER".
- **Headline:** the takeaway as a sentence, not a topic label.
- **Subtitle:** one sentence on what is shown and why it matters.
- **The visual**, with every mark labelled in text (name and value).
- **Footer:** the data source or method plus the key statistic, and "1 / 3".

**Look at the rendered PNGs before delivering.** Dense cards overflow easily, so cut words before shrinking fonts. Save them to `<project>/images/1-<topic>.png`, `2-<topic>.png` and `3-<topic>.png`, embed them side by side (32% width each) in the README under "In one sentence", and send them to the user.

### 5. Draft the LinkedIn post

Give the post in the chat, ready to paste. Follow this structure:

1. **Hook (1–2 lines):** the surprising or counter-intuitive part, not "I'm happy to share".
2. **The question,** in one plain sentence.
3. **The twist:** why the obvious approach would have misled you (matches cards 1–2).
4. **What we did:** 2–3 short lines, with one technique named and explained in a few words.
5. **The result:** matches card 3, in tangible numbers.
6. **The lesson** that generalizes beyond the project (one line).
7. **Credit:** teammates and course/university, and the user's own part.
8. **Link to the project folder on GitHub,** then 3–5 hashtags.

Aim for 150–250 words, short paragraphs and no emoji walls. Suggest tagging teammates, and attaching the cards as a carousel/multi-image post (cards in story order).

### 6. Pre-publish checklist (raise these with the user, don't block on them)

- Teammates are fine with their names being public. (They agreed for the first project, but ask again for new teammates.)
- Personal identifiers in reports (student IDs, emails) are intentional.
- The dataset is public or the course allows sharing it.
- Every number in the README, cards and post matches the report.

### 7. Publish

Commit on the working branch with a clear message and push. Open a PR to `main` and merge it **only when the user says to merge**. Then give them the project folder URL: `https://github.com/imadeddinedj19/University-Projects/tree/main/<project-folder>`.
