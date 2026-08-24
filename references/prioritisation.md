# How priority is derived

A crawl error matters in proportion to the page it sits on. A missing alt text on the
most visited page of the site is worth more attention than a broken link on a page
nobody has opened in two years. Screaming Frog cannot know this, which is why its
export has no useful order.

## Relevance classes

Every URL is placed in one of four classes, from performance data where it exists.

| Class | Condition | Meaning |
|---|---|---|
| **A** | ≥ 10 clicks or ≥ 1,000 impressions in 90 days, or SISTRIX traffic ≥ 50 | earns traffic today |
| **B** | ≥ 1 click or ≥ 100 impressions, or SISTRIX traffic ≥ 5 | is seen in search |
| **C** | ≥ 10 impressions | barely visible |
| **D** | none of the above | no search presence at all |

Thresholds are defaults and can be overridden. They are deliberately generous at the
bottom: the aim is to exclude pages that genuinely have nothing, not to build a tight
ranking.

**Class D never produces a task.** Those pages go onto the decision list as noindex or
merge candidates instead. Fixing an alt text on a page with no visibility is work with
no return, and putting it in a list makes the whole list look like busywork.

## Without performance data

If neither Search Console nor SISTRIX is available, relevance falls back to crawl
signals: click depth and the number of unique internal links pointing at a page. A page
at depth 1 or with 50+ inbound internal links is treated as A, and so on.

This is a proxy and a weak one — it measures what the site's own navigation considers
important, not what users do. Whenever this fallback is used, the workbook says so on
its first sheet, so nobody mistakes it for measured relevance.

## From relevance to priority

`priority = severity of the finding + penalty for weak relevance`

Severity is a property of the finding type: a server error is severity 1, a heading gap
is severity 4. The penalty adds nothing for classes A and B, one step for C and two for D.

The effect is that a severe problem on a strong page always outranks a cosmetic problem
on a weak one, while a severe problem on a weak page can still fall behind a moderate
problem on a strong one. That is the intended behaviour.

## Confidence, separately

Priority says how much a fix is worth. Confidence says how sure the proposed fix is.
They are independent and both are shown.

| Confidence | Meaning | Who acts |
|---|---|---|
| `safe` | the replacement target is established and the link text supports it | implementer, no questions |
| `check` | a plausible proposal that should be read against the link text | implementer, with a glance |
| `open` | no candidate found in the crawl | lead decides first |
| `remove` | expired content, the link is dropped without replacement | implementer, no questions |

The rules that produce these are ordered by the strength of their evidence, and every
row carries the reason in plain language, so the recipient can judge the proposal rather
than trust it.

The critical rule: a candidate found by URL similarity is downgraded from `safe` to
`check` whenever the visible link text contradicts it. Without that cross-check, URL
matching confidently proposes a page about a completely different topic that happens to
share a path segment — which is exactly the kind of mistake that destroys trust in the
whole document.

## Order inside a sheet

Rows are sorted by severity, then relevance class, then confidence, then clicks. The
result is that the recipient can work strictly top to bottom and stop whenever time runs
out, with the assurance that what remains below is worth less than what is already done.

Every workbook says this explicitly, because a list nobody is expected to finish is only
demoralising if that is not stated up front.
