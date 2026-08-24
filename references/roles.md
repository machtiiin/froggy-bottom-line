# Who gets which finding

The point of splitting by role is not tidiness. It is that a person who receives tasks
they cannot carry out stops reading the file. An editor handed server configuration
issues concludes the whole list is not for them.

## The four roles

**`editor` — editorial**
Everything changeable through the CMS on a single page. Links inside content, page
titles, meta descriptions, headings, alternative texts on images hosted by the site
itself. No server topics, no templates, no strategy.

**`tech` — internal technical contact**
Everything that lives outside page content: status codes, server errors, sitemap
generation, redirect rules, chains, loops, hreflang. Usually a handful of rows, but
each one blocks something.

**`agency` — agency or development**
Anything requiring a change to a template, a shared block or a system boundary. Broken
links traced back to one reused module land here, as do images embedded from a system
the client does not control. These are few tasks with wide reach.

**`lead` — project lead or SEO**
Decisions, not implementation. Where should a broken link point now. Should this thin
page be expanded, merged or set to noindex. Which pages deserve more internal links.
Everything here has to be resolved *before* the other roles can finish their lists.

## Mapping

| Finding | Role | Approval needed |
|---|---|---|
| Broken link in content | editor | no |
| Broken link to expired content | editor | no |
| Broken link from a shared block | agency | no |
| Link pointing at a redirect | editor | no |
| Server error | tech | no |
| No response | tech | no |
| Sitemap contains dead addresses | tech | no |
| Redirect chain / loop / ends on 404 | tech | no |
| Hreflang issue | tech | no |
| Page title missing | editor | yes |
| Duplicate page title | editor | yes |
| Meta description missing / duplicate | editor | yes |
| Main heading missing | editor | no |
| Several main headings | editor | no |
| Gap in heading structure | editor | no |
| Image without alternative text (own system) | editor | no |
| Image without alternative text (external system) | agency | yes |
| Image file too large | agency | no |
| Page with hardly any content | lead | yes |
| Candidate for noindex | lead | yes |
| Target decision for broken links | lead | yes |
| Orphan page | lead | yes |
| Important page rarely linked | lead | yes |
| Page only reachable via navigation | lead | yes |
| Important page sits too deep | agency | yes |
| Internal linking bypasses strong pages | lead | yes |

## The approval column

Two classes, never mixed in one sheet without being marked:

- **no** — the row contains everything needed. Nothing to decide, just do it.
- **yes** — the row contains a proposal. It needs sign-off before anyone acts on it.

Every text this skill drafts, whether a page title or an alternative text, is a
proposal. The skill does not put words on a client's website on its own authority.

## Dependency between roles

`lead` blocks `editor`. Broken links with no confident target sit in the editor's list
as `open` and cannot be worked until the lead has filled the decision sheet. Say this
when handing the files over, otherwise the editor hits the wall on day two and stops.

The recommended minimum handover is therefore `editor` **and** `lead`, even when the
client only asked for a list for their editor.
