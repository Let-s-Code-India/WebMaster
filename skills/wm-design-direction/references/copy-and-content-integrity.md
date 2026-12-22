# Copy and content integrity

Copy is part of the design. Specific, honest copy is the fastest way to stop a page reading as generated.

## Contents
1. Voice
2. Headlines and calls to action
3. Filler to remove
4. Punctuation and sentence habits
5. Real-content slots
6. Claims and numbers
7. Alt text and microcopy
8. Checklist

## 1. Voice

Define three voice rules and a sample sentence in `DESIGN.md`, for example: "Plain words, short sentences, name the thing. Example: 'We keep the books for harbours with fewer than twenty staff.'" Write for one reader, not "users". Prefer verbs and nouns to adjectives. Keep sentences under about 25 words, mixing lengths for rhythm.

## 2. Headlines and calls to action

- A headline states the offer or the point of view with a concrete detail: who, what, where, how many.
- Subheads add the mechanism or proof, not a restatement.
- CTAs say what happens next: "Book a site visit", "Download the 2026 rate card", "Start the 14-minute setup". Avoid "Get started", "Learn more", "Submit" when a precise verb exists.
- One primary CTA per view; the secondary is quieter.

## 3. Filler to remove

Delete or replace: seamless, effortless, revolutionary, game-changing, cutting-edge, next-generation, robust, powerful, leverage, empower, elevate, unlock, supercharge, streamline, holistic, synergy, "in today's fast-paced world", "take your X to the next level", "journey", "transform your business". Replace each with the real benefit or mechanism: what changes, by how much, for whom, evidenced by what.

## 4. Punctuation and sentence habits

- Em dashes: at most one or two per page. Use commas, periods, colons or parentheses.
- Avoid the "It is not X, it is Y" and "Not just X, but Y" patterns; state the claim directly.
- Avoid triplets by reflex ("fast, simple, powerful"); use the number of items the content has.
- Avoid rhetorical questions as headlines unless the answer is the next line.
- Use sentence case for headings unless the brand uses title case.

## 5. Real-content slots

When real material is needed and not provided, leave a visible, labelled slot instead of inventing it:

```
[[REAL: customer quote, full name, role, written permission]]
[[REAL: product screenshot 1600x1000, light theme]]
[[REAL: founder photo 4:5, natural light]]
[[REAL: client logos with permission]]
```

In HTML, a slot is a `<figure data-slot="...">` with a visible dashed outline, the aspect ratio, and the caption text above. List every slot in the hand-off. Do not ship a production page with open slots unless the owner accepts.

## 6. Claims and numbers

- Use only numbers the owner supplied or that you can source; cite the source and date in an adjacent note or the hand-off.
- Superlatives ("best", "No. 1", "fastest") need proof; otherwise remove.
- Do not fabricate awards, press mentions, certifications or customer counts.
- Prices, availability and legal statements come from the owner or an official source.

## 7. Alt text and microcopy

- Alt text describes function or content in one sentence; decorative images get empty alt. Do not start with "image of".
- Error messages say what happened and what to do: "Card declined. Try another card or use UPI."
- Empty states explain why it is empty and offer the first action.
- Buttons use verbs; destructive buttons name the object: "Cancel order".
- Placeholder text is a hint, never the label.

## 8. Checklist

1. Headline has a concrete detail.
2. CTAs name the next step.
3. No filler words from section 3.
4. At most two em dashes on the page; no "not X, it is Y" constructions.
5. No invented proof; slots are labelled.
6. Alt text and error messages written.
7. Reading level and tone match the audience.
