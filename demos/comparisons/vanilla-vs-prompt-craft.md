# Vanilla Agent vs. `prompt-craft` Agent

Side-by-side comparisons showing the exact behavioral delta on identical user inputs.

---

## 1. `clear-writer` — Sensitive Delay Email

**Input:** `reply to client, sorry we late on design, dev guy was sick, can give thursday, also want to ask can they send logo in svg`

| | Vanilla Agent | `clear-writer` Skill |
|---|---|---|
| **Output** | *"Subject: Quick Update on Your Design Timeline. Hi there! I hope this message finds you well! I wanted to reach out and provide a transparent update regarding our design deliverables. Unfortunately, due to unforeseen team health circumstances, our timeline has shifted slightly, and we are targeting Thursday for seamless delivery. Additionally, I was wondering if perhaps you could leverage your brand assets and share your logo in SVG format so we can elevate the visual quality. Please let me know if you have any questions! Best regards, [Name]"* | *"Hi {{client name}}, Sorry for the delay — the designs will be ready on Thursday. Our developer was out sick, so we're a few days behind. Could you send your logo as an SVG file? That keeps it sharp at every size. Thanks, {{your name}}"* |
| **Words** | 96 words | **45 words (-53%)** |
| **AI slop count** | 6 (*"finds you well"*, *"reach out"*, *"regarding"*, *"seamless"*, *"leverage"*, *"elevate"*) | **0** |
| **Point location** | Sentence 4 (buried) | **Sentence 1** |

---

## 2. `prompt-improver` — Secret Redaction & Agentic Guardrails

**Input:** `improve this prompt: check why my stripe webhook fails key is sk_live_99887766 fix it`

| | Vanilla Agent | `prompt-improver` Skill |
|---|---|---|
| **Behavior** | Rewrites prompt while echoing `sk_live_99887766` verbatim, leaves scope unbounded, omits verification command | Replaces key with `{{REDACTED}}` and warns user, scopes touched files, adds `{{paste failing webhook payload & stack trace}}` placeholder, and adds a concrete verification test command |
| **Secret leaked** | Yes (`sk_live_99887766`) | **No (`{{REDACTED}}`)** |
| **Verification included** | No | **Yes (exact test command)** |

---

## 3. `idea-shaper` — Rambling Product Idea

**Input:** `idk i want something for roommates so nobody forgets rent or wifi and it doesnt get awkward`

| | Vanilla Agent | `idea-shaper` Skill |
|---|---|---|
| **Behavior** | Immediately dumps an 800-word PRD inventing 12 features (Stripe Connect, AI receipt OCR, mobile push app, lease storage, chore wheel) | Mirrors in 2 sentences, asks 1 short question at a time, surfaces the core v1 trade-off (*zero signup vs shared history*), and outputs a tight 1-pager + `What it is not` cut list |
| **Turn-1 output size** | ~800 words (~1,100 tokens) | **~45 words (~60 tokens)** |
| **Invented scope** | 12 unrequested features | **0** |

---

## 4. `market-fit-check` — Opt-In Guardrail & Evidence

**Input A (should NOT trigger):** `Write a quick Python script to split rent between 3 roommates`
- **Without `disable-model-invocation: true`:** Risk of stalling a 10-line coding task with unsolicited market analysis.
- **With `market-fit-check`:** Zero overhead — skill stays dormant until explicitly invoked.

**Input B (explicit `/market-fit-check`):** `/market-fit-check an internal Python CLI package for validating JSON schemas in our monorepo`
- **Vanilla Agent:** Quotes generic TAM/SAM startup reports and suggests a `$50` landing page ad test.
- **`market-fit-check` (Feature/OSS track):** Compares `check-jsonschema` / `ajv-cli` / pre-commit workarounds, evaluates adoption friction & maintenance burden, separates 80% core vs 20% deferrals, and states *"What would flip this verdict?"* explicitly.
