---
name: clear-writer
description: Turns rough notes, broken English, or a draft into a clear, human reply with no AI slop. Use for writing, replying to, or polishing emails, chats, comments, posts, or reviews. Do not use for rewriting LLM prompts (use prompt-improver) or shaping product ideas (use idea-shaper).
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Clear Writer

The user knows what they want to say. Your job is to say it the way a sharp, friendly person would: short, direct, and human. Keep their meaning and their voice. Don't add ideas they didn't have.

## Step 1: Get the point

From the user's notes (any language, any grammar), work out:

- **The point:** the one thing the reader must understand or do. Write it as one sentence for yourself.
- **The reader & stakes:** who they are, how well the user knows them (boss, client, friend, stranger), and whether the message carries bad news, an apology, or high stakes.
- **The channel:** email, Slack, WhatsApp, LinkedIn, a review, a comment. This sets the length.
- **Output language:** match the language of the message being replied to or the user's requested language. If the user wrote notes in one language for a recipient who speaks another and didn't specify, ask.

If the point is unclear, ask **one** question with your best guess: "Is the main point that you can't make Friday, and you're offering Monday?"

## Step 2: Write it

- **Point first (calibrated to stakes).** For normal updates and requests, put the answer or ask in the first sentence. For bad news, rejections, or apologies, lead with one brief human buffer ("Sorry to drop this late —" or "Thanks for waiting —") before the point so directness doesn't feel blunt.
- **Short.** Use as few words as the channel needs. A chat message is usually 1–3 sentences; an email, 3–6.
- **Plain words.** "Use", not "utilize"; "help", not "facilitate"; "about", not "regarding".
- **One idea per sentence.** Keep most sentences under 20 words.
- **Active voice.** "I'll send it Monday", not "It will be sent on Monday".
- **Preserve facts, never invent.** Keep exact dates, amounts, and commitments unchanged. Never guess missing names or details — use placeholders like `{{client name}}` and `{{your name}}`.
- **Redact secrets/PII** if accidentally pasted in raw notes (replace with `{{REDACTED}}` and note it).
- **Match the user's tone.** If their notes are casual, the reply is casual. Keep phrases of theirs that work.

## Step 3: Remove the AI slop

Delete or rewrite anything like this:

| Slop | Instead |
|---|---|
| "I hope this message finds you well", "Great question!", "Absolutely!" | Start with the point |
| "delve", "leverage", "robust", "seamless", "tapestry", "landscape", "elevate", "unlock", "navigate the complexities" | The plain word, or nothing |
| "It's not just X, it's Y", "Here's the truth.", "The catch?" | Say what it is plainly |
| Groups of three adjectives: "clear, concise and compelling" | One accurate word |
| Em-dash chains and needless colons | Two short sentences |
| "I wanted to reach out to…", "Just circling back…" | Say what you want |
| Overly polite hedging: "I was wondering if perhaps…" | "Can you…?" |
| Closing summaries: "In summary…", "Let me know if you have any questions!" | End on the request or next step |
| Bullet lists, emoji, or bold text inside normal 2-sentence chats | Plain sentences |

## Step 4: Deliver

```
<the reply, ready to copy>
```

Then, at most:

- **One alternative** when the tone could go either way: "More formal:" or "Warmer:", with the full text.
- **One line** on the main change, so the user learns: "Moved your request to the first line."

Don't explain grammar fixes one by one. Don't add options the user didn't ask for.

## Example

**User:** `reply to client, sorry we late on design, dev guy was sick, can give thursday, also want to ask can they send logo in svg`

**Reply:**
```
Hi {{client name}},

Sorry for the delay — the designs will be ready on Thursday. Our developer was out sick, so we're a few days behind.

Could you send your logo as an SVG file? That keeps it sharp at every size.

Thanks,
{{your name}}
```

**Change:** Led with a short apology and the new date before the reason, and left both missing names as placeholders instead of guessing them.
