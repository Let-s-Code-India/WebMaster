---
name: wm-hosting-infra-and-cost
description: Chooses hosting, backend services and AI compute by verified cost. Runs a three-step method (shortlist from a qualitative catalogue, verify live official pricing and quotas with dates and sources, estimate monthly cost for realistic workloads with low, expected and high scenarios), explains free-tier traps, architecture tiers, region and India billing concerns, budget alerts, and how to use Kaggle, Colab and other GPU or TPU options and LLM APIs sensibly. Use when picking a host, database, auth, storage or email service, when asked what a project will cost, when comparing Google Cloud, Azure, Cloudflare or other providers, or when planning model training or inference on a budget.
---

# Hosting, infrastructure and cost

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Prices and free tiers change often. This skill never relies on remembered numbers: it shortlists from structure, verifies live, and computes with arithmetic you can audit.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. The three-step method

1. **Shortlist (our data).** From `data/service-catalog.json` and your requirements, pick two to four candidates per need (hosting, database, auth, storage, email, search, analytics, AI compute). The catalogue holds categories, pricing dimensions, free-tier shapes, traps and verification queries, and deliberately no prices.
2. **Verify live (official sources).** For each shortlisted service open the official pricing and limits pages (see `references/live-research-protocol.md`), record unit prices, free allowances, overage behaviour, regions, the page URL and the date you read it.
3. **Estimate and report.** Convert the PRD into usage numbers, fill `estimate.json` (`data/estimate-example.json` shows the shape) and run:

```
python3 scripts/cost_estimate.py estimate.json --max-age-days 30 --strict --markdown cost-report.md
```

The script multiplies verified unit prices by quantities for low, expected and high scenarios, applies free allowances, flags free-tier cliffs, converts to INR when you supply a verified exchange rate, and refuses (with `--strict`) to treat unsourced, unverified or stale numbers as facts. Present the report with its sources and dates and say what was not verified.

## 2. Turn the product into usage numbers

| Driver | How to estimate | Feeds |
|---|---|---|
| Visits and page views | Monthly visitors x pages per visit | Requests, bandwidth |
| Page weight | Average transferred size from `../wm-performance-a11y-seo/scripts/page_audit.py` or Lighthouse | Bandwidth = page views x weight (for example 30,000 visits x 3 pages x 1.2 MB is about 108 GB) |
| Media | Hero video and image weight, number of downloads | Bandwidth, storage |
| API calls | Users x actions per user x calls per action | Function invocations, database operations |
| Data size | Records x size x growth | Database storage, backups |
| Build and deploy | Commits per month x build minutes | CI minutes |
| Email and SMS | Users x messages | Per-message fees |
| AI features | Requests x (input plus output tokens) x unit price; or GPU hours | LLM API or GPU cost |
| Seats | Team members who need accounts | Per-seat pricing |

Use three scenarios: low (half), expected, high (three times or the plausible spike). Add the cost of the next tier if the high case crosses a limit.

## 3. Architecture tiers (cheapest that works)

| Tier | Shape | Typical use |
|---|---|---|
| 0 | Static files on a CDN or static host | Brochure sites, portfolios, docs |
| 1 | Static plus a few serverless functions and a managed database | Forms, light apps, MVPs |
| 2 | Managed app platform or container service with managed database | Growing apps with steady traffic |
| 3 | VPS or cloud VMs you operate | Predictable cost at scale, special requirements |
| 4 | Orchestrated clusters, multi-region | Large scale only; avoid until needed |

`references/architecture-tiers.md` has trade-offs, upgrade triggers and an exit plan for each. Start at the lowest tier that satisfies the PRD.

## 4. Free-tier traps (check each for the chosen service)

- Free projects that pause or sleep after inactivity; cold starts.
- Commercial-use restrictions on hobby or free plans.
- Egress and bandwidth charges that dwarf compute.
- Overage behaviour: hard stop, throttling or automatic billing.
- Per-operation pricing (reads, writes, invocations) exploding with chatty code or bots.
- Build minutes, seats, preview deployments and log retention limits.
- Credits that expire; promotional pricing that ends.
- Always-on services billed when idle (managed databases, NAT gateways, load balancers).
- Currency and tax: foreign-currency card payments, GST on invoices, minimum charges.

Set budget alerts and, where possible, hard spending caps on every paid account; put per-user and global limits on endpoints that cost money (email, SMS, AI).

## 5. Region, performance and India notes

- Put compute and data near users (for Indian audiences check Mumbai or Delhi regions) and close to each other; cross-region traffic costs money and time.
- CDN everything static; cache aggressively; compress.
- Billing: check INR billing options, GST invoicing, international card requirements and payment-method rules of each provider.
- Data residency and compliance needs affect region choice (`wm-legal-and-launch`).
- Domains, email deliverability and DNS belong in the budget (`wm-services-and-integrations`).

## 6. AI compute and LLM costs

`references/ai-compute-guide.md` covers Kaggle notebooks (free GPU/TPU under quotas), Google Colab (free and paid tiers), pay-per-use GPU clouds and hosted LLM APIs: what each is good for, the honest limits (they are for training and experiments, not for serving production traffic), the official way to automate Kaggle runs and fetch results, quota and pricing verification, and a break-even method for API versus self-hosting. Verify every quota and price live; they change.

## 7. Report format

Deliver: recommended stack with one alternative; cost table (low, expected, high) with sources and dates; the three biggest cost risks; the first limit you will hit and the next tier's price; budget alert settings; an exit plan (how to move if prices change). Keep INR conversions explicit with the exchange-rate source and date.

## 8. Agent pitfalls

- Quoting prices from memory; mixing old blog posts with official pages.
- Estimating only compute and forgetting bandwidth, storage, email and seats.
- Recommending free tiers for production commercial use without checking terms.
- Ignoring idle costs and minimum charges.
- Choosing multi-cloud complexity for a small site.
- No budget alerts or spending caps.

## Scripts, data and references

- `scripts/cost_estimate.py`: arithmetic with verified inputs, scenarios, stale and unsourced detection, INR conversion (`--strict`, `--markdown`).
- `data/service-catalog.json`: qualitative catalogue of 37 services with pricing dimensions, free-tier shapes, traps and search queries.
- `data/estimate-example.json`: input shape (numbers deliberately unverified).
- `references/live-research-protocol.md`: how to verify pricing and quotas properly.
- `references/architecture-tiers.md`: tiers, triggers, exit plans.
- `references/ai-compute-guide.md`: Kaggle, Colab, GPU clouds, LLM APIs.
