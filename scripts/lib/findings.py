# -*- coding: utf-8 -*-
"""The finding catalogue: what can be wrong, who fixes it, and how it is explained.

Every entry carries plain-language text in German and English. The wording is
written for someone who has never used an SEO tool: it says which page to open,
what to change there, and how to tell when the job is done. Nothing in here
assumes the reader knows what a canonical or a status code is.

roles   editor  | content changes inside the CMS
        tech    | server, status codes, sitemap, redirect rules, hreflang, robots
        agency  | template, theme and system-level work, needs a developer
        lead    | decisions the client's SEO lead or consultant has to make
"""

LEVELS = {1: "hard errors", 2: "metadata, headings and images", 3: "internal linking and architecture"}

CATALOGUE = {
    # ------------------------------------------------------------ level 1
    "broken_link_content": dict(
        level=1, role="editor", severity=1, approval=False,
        de_title="Toter Link im Inhalt",
        en_title="Broken link in content",
        de_task="Öffne die Seite im Redaktionssystem, suche den Link mit dem angegebenen Linktext und "
                "trage die neue Zieladresse ein. Der sichtbare Text bleibt unverändert.",
        en_task="Open the page in your CMS, find the link with the given link text and replace its "
                "target address. Leave the visible text as it is.",
        de_why="Besucher landen auf einer Fehlerseite und springen ab. Häufen sich tote Links auf einer "
               "Seite, stuft Google sie als schlecht gepflegt ein.",
        en_why="Visitors hit an error page and leave. A page with many dead links reads as neglected to "
               "search engines.",
        de_done="Der Link öffnet die neue Seite, ohne Fehlermeldung.",
        en_done="The link opens the new page without an error."),

    "broken_link_remove": dict(
        level=1, role="editor", severity=2, approval=False,
        de_title="Toter Link auf abgelaufenen Inhalt",
        en_title="Broken link to expired content",
        de_task="Der Link zeigt auf eine abgelaufene Veranstaltung oder ein altes Formular. Entferne den "
                "Link, lass den Text stehen. Nichts löschen außer der Verlinkung selbst.",
        en_task="The link points at an expired event or an old form. Remove the link but keep the text. "
                "Delete nothing except the link itself.",
        de_why="Für abgelaufene Inhalte gibt es keinen sinnvollen Ersatz. Ein Link ins Leere ist schlechter "
               "als gar kein Link.",
        en_why="There is no sensible replacement for expired content, and a dead link is worse than none.",
        de_done="Der Text ist noch da, aber nicht mehr anklickbar.",
        en_done="The text is still there but no longer clickable."),

    "broken_link_template": dict(
        level=1, role="agency", severity=1, approval=False,
        de_title="Toter Link aus einem wiederkehrenden Baustein",
        en_title="Broken link from a shared building block",
        de_task="Diese Links stammen aus einem Baustein, der auf mehreren Seiten gleich eingebunden ist. "
                "Korrigiere ihn einmal an der Quelle, nicht auf jeder Seite einzeln. Ergibt der Baustein "
                "ohne die Links keinen Sinn, entferne ihn und notiere das.",
        en_task="These links come from a block that is reused across pages. Fix it once at the source, not "
                "page by page. If the block makes no sense without the links, remove it and note that.",
        de_why="Ein einziger Fehler im Baustein erzeugt hunderte tote Links. Das ist der größte Hebel im "
               "gesamten Projekt.",
        en_why="One mistake in a shared block produces hundreds of dead links. This is the single biggest "
               "lever in the whole project.",
        de_done="Der Baustein verweist auf gültige Seiten oder ist entfernt.",
        en_done="The block points at valid pages or is gone."),

    "server_error": dict(
        level=1, role="tech", severity=1, approval=False,
        de_task="Diese Adresse liefert einen Serverfehler. Ursache im Log prüfen und beheben. Solange der "
                "Fehler besteht, ist die Seite für Besucher und Suchmaschinen nicht erreichbar.",
        en_task="This address returns a server error. Check the logs and fix the cause. While it persists "
                "the page is unreachable for visitors and search engines.",
        de_title="Serverfehler", en_title="Server error",
        de_why="Serverfehler sind der schwerste Fehlertyp. Google nimmt betroffene Seiten aus dem Index, "
               "wenn sie länger anhalten.",
        en_why="Server errors are the most severe class. Search engines drop affected pages if they last.",
        de_done="Die Adresse liefert wieder Status 200.",
        en_done="The address returns status 200 again."),

    "no_response": dict(
        level=1, role="tech", severity=1, approval=False,
        de_title="Keine Antwort vom Server",
        en_title="No response from server",
        de_task="Der Server hat auf diese Adresse gar nicht geantwortet, meist Zeitüberschreitung oder ein "
                "DNS-Problem. Erreichbarkeit prüfen.",
        en_task="The server did not answer at all, usually a timeout or a DNS problem. Check availability.",
        de_why="Nicht erreichbare Adressen verbrauchen Crawl-Budget und liefern Besuchern nichts.",
        en_why="Unreachable addresses burn crawl budget and give visitors nothing.",
        de_done="Die Adresse antwortet zuverlässig.",
        en_done="The address responds reliably."),

    "sitemap_404": dict(
        level=1, role="tech", severity=2, approval=False,
        de_title="XML-Sitemap enthält tote Adressen",
        en_title="XML sitemap contains dead addresses",
        de_task="Die Sitemap listet Adressen, die einen Fehler liefern. Die Erzeugung der Sitemap so "
                "anpassen, dass nur erreichbare Seiten ausgegeben werden.",
        en_task="The sitemap lists addresses that return an error. Adjust sitemap generation so only "
                "reachable pages are listed.",
        de_why="Die Sitemap ist die Empfehlungsliste an Google. Stehen dort Fehlerseiten, verliert sie an "
               "Glaubwürdigkeit und Crawl-Budget wird verschwendet.",
        en_why="The sitemap is your recommendation list to search engines. Errors in it waste crawl budget.",
        de_done="Die Sitemap enthält ausschließlich erreichbare Adressen.",
        en_done="The sitemap contains only reachable addresses."),

    "missing_title": dict(
        level=1, role="editor", severity=1, approval=True,
        de_title="Seitentitel fehlt",
        en_title="Page title missing",
        de_task="Der Seite fehlt der Titel, der in den Suchergebnissen als Überschrift erscheint. Trage "
                "einen Titel ein, der in wenigen Worten sagt, worum es auf der Seite geht.",
        en_task="This page has no title, the headline shown in search results. Add one that says in a few "
                "words what the page is about.",
        de_why="Ohne Titel erfindet Google selbst eine Überschrift, meist eine schlechtere.",
        en_why="Without a title search engines invent one, usually a worse one.",
        de_done="Die Seite hat einen eigenen, zur Seite passenden Titel.",
        en_done="The page has its own title that matches its content."),

    "missing_h1": dict(
        level=1, role="editor", severity=3, approval=False,
        de_title="Hauptüberschrift fehlt",
        en_title="Main heading missing",
        de_task="Der Seite fehlt die Hauptüberschrift. Prüfe, ob oben auf der Seite ein Text steht, der als "
                "Überschrift gedacht ist, aber als normaler Text formatiert wurde, und stelle ihn auf "
                "Überschrift 1 um. Gibt es gar keine Überschrift, notiere das.",
        en_task="This page has no main heading. Check whether the text at the top is meant as a heading but "
                "formatted as normal text, and switch it to Heading 1. If there is none at all, note it.",
        de_why="Die Hauptüberschrift sagt Besuchern und Google in einem Satz, worauf sie gelandet sind.",
        en_why="The main heading tells visitors and search engines in one line what they landed on.",
        de_done="Die Seite hat genau eine Hauptüberschrift.",
        en_done="The page has exactly one main heading."),

    "empty_page": dict(
        level=1, role="lead", severity=2, approval=True,
        de_title="Seite ohne nennenswerten Inhalt",
        en_title="Page with hardly any content",
        de_task="Diese Seite enthält kaum Text. Entscheiden: Inhalt ergänzen, mit einer stärkeren Seite "
                "zusammenlegen oder auf noindex setzen. Nicht ohne Entscheidung löschen.",
        en_task="This page has almost no text. Decide: add content, merge it into a stronger page, or set it "
                "to noindex. Do not delete it without a decision.",
        de_why="Dünne Seiten ziehen die Bewertung des gesamten Bereichs nach unten, in dem sie liegen.",
        en_why="Thin pages drag down how the whole section they sit in is judged.",
        de_done="Die Seite hat Inhalt, ist zusammengelegt oder steht auf noindex.",
        en_done="The page has content, is merged, or is set to noindex."),

    "prune_candidate": dict(
        level=1, role="lead", severity=3, approval=True,
        de_title="Kandidat für noindex",
        en_title="Candidate for noindex",
        de_task="Diese Seite hat keinerlei Sichtbarkeit in der Suche. Prüfen, ob sie auf noindex gesetzt "
                "oder mit einer ähnlichen Seite zusammengelegt werden soll. Das ist eine Entscheidung, "
                "keine Aufgabe für die Umsetzung.",
        en_task="This page has no search visibility at all. Decide whether to set it to noindex or merge it "
                "with a similar page. This is a decision, not an implementation task.",
        de_why="Seiten ohne Sichtbarkeit binden Crawl-Budget und verwässern das Themenprofil der Domain.",
        en_why="Pages without visibility tie up crawl budget and dilute the site's topical profile.",
        de_done="Entscheidung getroffen und vermerkt.",
        en_done="Decision made and recorded."),

    "link_target_decision": dict(
        level=1, role="lead", severity=1, approval=True,
        de_title="Zielentscheidung für tote Links",
        en_title="Target decision for broken links",
        de_task="Für jede kaputte Adresse einmal festlegen, worauf der Link künftig zeigen soll. Ein "
                "Vorschlag steht daneben, sofern sich einer belegen ließ. Sobald die Spalte ausgefüllt ist, "
                "kann die Umsetzung ohne weitere Rückfragen laufen.",
        en_task="Decide once per broken address where the link should point from now on. A proposal is given "
                "wherever one could be substantiated. Once this column is filled, implementation can run "
                "without further questions.",
        de_why="Dieselbe kaputte Adresse steckt oft in dutzenden Links. Die Entscheidung fällt einmal, die "
               "Umsetzung folgt daraus automatisch. Wer sie den Umsetzenden überlässt, bekommt dutzende "
               "unterschiedliche Antworten.",
        en_why="The same broken address often sits in dozens of links. Decide once and implementation "
               "follows. Leaving it to whoever implements produces dozens of different answers.",
        de_done="Jede Zeile trägt ein endgültiges Ziel oder den Vermerk, dass der Link entfällt.",
        en_done="Every row carries a final target or a note that the link is dropped."),

    "hreflang_issue": dict(
        level=1, role="tech", severity=2, approval=False,
        de_title="Fehler in der Sprachauszeichnung (hreflang)",
        en_title="Language annotation issue (hreflang)",
        de_task="Die Sprachverknüpfung zwischen den Länderversionen ist fehlerhaft. Details stehen in der "
                "Zeile. Verweise müssen wechselseitig sein und auf erreichbare Adressen zeigen.",
        en_task="The language links between country versions are broken. Details are in the row. References "
                "must be reciprocal and point at reachable addresses.",
        de_why="Ohne saubere Sprachauszeichnung zeigt Google Besuchern die falsche Länderversion.",
        en_why="Without clean language annotation search engines serve visitors the wrong country version.",
        de_done="Jede Sprachversion verweist wechselseitig auf ihre Gegenstücke.",
        en_done="Every language version references its counterparts reciprocally."),

    "redirect_chain": dict(
        level=1, role="tech", severity=3, approval=False,
        de_title="Weiterleitungskette",
        en_title="Redirect chain",
        de_task="Diese Adresse läuft über mehrere Weiterleitungen zum Ziel. Regel so anpassen, dass sie in "
                "einem Schritt am Endziel ankommt.",
        en_task="This address travels through several redirects. Adjust the rule so it reaches the final "
                "target in one step.",
        de_why="Jede Station kostet Ladezeit und schwächt die Wirkung des Links.",
        en_why="Every hop costs load time and weakens the link.",
        de_done="Die Adresse leitet in einem Schritt weiter.",
        en_done="The address redirects in a single step."),

    "redirect_loop": dict(
        level=1, role="tech", severity=1, approval=False,
        de_title="Weiterleitungsschleife",
        en_title="Redirect loop",
        de_task="Diese Adresse leitet im Kreis, die Seite ist damit unerreichbar. Widersprüchliche Regeln in "
                "der Serverkonfiguration auflösen.",
        en_task="This address redirects in a circle, making the page unreachable. Resolve the conflicting "
                "rules in the server configuration.",
        de_why="Eine Schleife macht die Seite für alle unerreichbar, für Besucher wie für Google.",
        en_why="A loop makes the page unreachable for everyone, visitors and search engines alike.",
        de_done="Die Adresse erreicht ihr Ziel.",
        en_done="The address reaches its target."),

    "redirect_to_404": dict(
        level=1, role="tech", severity=2, approval=False,
        de_title="Weiterleitung endet auf einer Fehlerseite",
        en_title="Redirect ends on an error page",
        de_task="Die Weiterleitung funktioniert, ihr Ziel existiert aber nicht mehr. Neues Ziel eintragen "
                "oder die Regel entfernen.",
        en_task="The redirect works but its target no longer exists. Point it somewhere valid or remove the "
                "rule.",
        de_why="Der Besucher wird auf eine Fehlerseite geführt, das ist schlechter als gar keine "
               "Weiterleitung.",
        en_why="The visitor is guided onto an error page, which is worse than no redirect at all.",
        de_done="Die Weiterleitung endet auf einer funktionierenden Seite.",
        en_done="The redirect ends on a working page."),

    # ------------------------------------------------------------ level 2
    "link_to_redirect": dict(
        level=2, role="editor", severity=3, approval=False,
        de_title="Link zeigt auf eine Weiterleitung",
        en_title="Link points at a redirect",
        de_task="Der Link funktioniert, nimmt aber einen Umweg. Ersetze die alte Adresse durch die neue, "
                "beide stehen in der Zeile. Der Linktext bleibt unverändert.",
        en_task="The link works but takes a detour. Replace the old address with the new one, both are in "
                "the row. Leave the link text unchanged.",
        de_why="Umwege kosten Ladezeit und schwächen die Wirkung der internen Verlinkung.",
        en_why="Detours cost load time and weaken the effect of internal linking.",
        de_done="Der Link zeigt direkt auf die Zieladresse.",
        en_done="The link points straight at the target address."),

    "duplicate_title": dict(
        level=2, role="editor", severity=2, approval=True,
        de_title="Seitentitel doppelt vergeben",
        en_title="Duplicate page title",
        de_task="Mehrere Seiten tragen denselben Titel. Ergänze den Titel so, dass erkennbar wird, worum es "
                "auf genau dieser Seite geht. Ein vorhandener Markenzusatz am Ende bleibt stehen.",
        en_task="Several pages carry the same title. Extend it so it is clear what this specific page is "
                "about. Keep any brand suffix at the end.",
        de_why="Google kann Seiten mit identischem Titel nicht auseinanderhalten und zeigt oft die falsche.",
        en_why="Search engines cannot tell identical titles apart and often show the wrong page.",
        de_done="Jede Seite trägt einen eigenen Titel.",
        en_done="Every page carries its own title."),

    "title_length": dict(
        level=2, role="editor", severity=4, approval=True,
        de_title="Seitentitel zu lang oder zu kurz",
        en_title="Page title too long or too short",
        de_task="Der Titel wird in den Suchergebnissen abgeschnitten oder nutzt den Platz nicht. Auf eine "
                "Länge bringen, bei der die Aussage vollständig sichtbar bleibt.",
        en_task="The title is cut off in search results or wastes the available space. Bring it to a length "
                "where the message stays fully visible.",
        de_why="Ein abgeschnittener Titel verliert genau den Teil, der zum Klick überzeugt.",
        en_why="A truncated title loses exactly the part that earns the click.",
        de_done="Der Titel ist vollständig lesbar.",
        en_done="The title is fully readable."),

    "missing_meta_desc": dict(
        level=2, role="editor", severity=3, approval=True,
        de_title="Meta-Beschreibung fehlt",
        en_title="Meta description missing",
        de_task="Der Seite fehlt der Beschreibungstext unter dem Titel im Suchergebnis. Schreibe zwei Sätze, "
                "die sagen, was der Besucher auf der Seite findet.",
        en_task="This page has no description text under the title in search results. Write two sentences "
                "saying what the visitor will find on the page.",
        de_why="Ohne Beschreibung setzt Google einen beliebigen Textausschnitt ein. Das kostet Klicks.",
        en_why="Without one, search engines paste in an arbitrary snippet. That costs clicks.",
        de_done="Die Seite hat eine eigene Beschreibung.",
        en_done="The page has its own description."),

    "duplicate_meta_desc": dict(
        level=2, role="editor", severity=4, approval=True,
        de_title="Meta-Beschreibung doppelt vergeben",
        en_title="Duplicate meta description",
        de_task="Mehrere Seiten nutzen denselben Beschreibungstext. Formuliere ihn je Seite eigenständig.",
        en_task="Several pages use the same description. Rewrite it individually per page.",
        de_why="Gleiche Beschreibungen lassen die Seiten in den Suchergebnissen austauschbar wirken.",
        en_why="Identical descriptions make the pages look interchangeable in search results.",
        de_done="Jede Seite hat eine eigene Beschreibung.",
        en_done="Every page has its own description."),

    "multiple_h1": dict(
        level=2, role="editor", severity=4, approval=False,
        de_title="Mehrere Hauptüberschriften",
        en_title="Several main headings",
        de_task="Die Seite hat mehr als eine Hauptüberschrift. Die wichtigste behalten, die übrigen auf "
                "Überschrift 2 herabstufen.",
        en_task="This page has more than one main heading. Keep the most important one and demote the rest "
                "to Heading 2.",
        de_why="Mehrere gleichrangige Überschriften verwischen, worum es auf der Seite hauptsächlich geht.",
        en_why="Several top-level headings blur what the page is mainly about.",
        de_done="Genau eine Hauptüberschrift, alles andere darunter gestaffelt.",
        en_done="Exactly one main heading, everything else nested below."),

    "heading_gap": dict(
        level=2, role="editor", severity=4, approval=False,
        de_title="Lücke in der Überschriftenstruktur",
        en_title="Gap in the heading structure",
        de_task="Die Überschriftenebenen springen, zum Beispiel von Überschrift 1 direkt auf 3. Die "
                "Zwischenebene einziehen oder die Ebene anpassen.",
        en_task="Heading levels jump, for example from Heading 1 straight to 3. Insert the missing level or "
                "adjust the level used.",
        de_why="Screenreader und Suchmaschinen lesen die Gliederung über diese Ebenen.",
        en_why="Screen readers and search engines read the outline through these levels.",
        de_done="Die Ebenen folgen ohne Sprung aufeinander.",
        en_done="Levels follow each other without a jump."),

    "image_missing_alt": dict(
        level=2, role="editor", severity=3, approval=False,
        de_title="Bild ohne Bildbeschreibung",
        en_title="Image without alternative text",
        de_task="Suche das Bild in der Medienverwaltung und fülle das Feld Alternativtext. Beschreibe in "
                "einem kurzen Satz, was zu sehen ist. Ist das Bild reine Dekoration, trage eine leere "
                "Beschreibung ein, damit Vorleseprogramme es überspringen.",
        en_task="Find the image in your media library and fill the alternative text field. Describe in one "
                "short sentence what it shows. If it is purely decorative, enter an empty description so "
                "screen readers skip it.",
        de_why="Blinde Nutzer bekommen den Text vorgelesen, Google versteht darüber den Bildinhalt. "
               "Barrierefreiheit ist zudem gesetzlich gefordert.",
        en_why="Blind users have the text read out and search engines learn what the image shows. "
               "Accessibility is also a legal requirement.",
        de_done="Jedes Bild hat eine Beschreibung oder bewusst eine leere.",
        en_done="Every image has a description, or a deliberately empty one."),

    "image_external_alt": dict(
        level=2, role="agency", severity=4, approval=True,
        de_title="Bild ohne Beschreibung aus einem Fremdsystem",
        en_title="Image without description from an external system",
        de_task="Dieses Bild liegt nicht im eigenen System, sondern wird von außen eingebunden. Zuerst an "
                "drei Beispielen prüfen, ob sich im Redaktionssystem überhaupt ein Feld für die "
                "Bildbeschreibung findet. Erst danach entscheiden, ob das Paket bearbeitet werden kann.",
        en_task="This image is not hosted in your own system but embedded from elsewhere. First check on "
                "three examples whether the CMS offers a field for the description at all. Only then decide "
                "whether this package can be worked on.",
        de_why="Ohne diesen Vorabtest verteilt man tausende Aufgaben, die niemand ausführen kann.",
        en_why="Without this check you hand out thousands of tasks nobody is able to carry out.",
        de_done="Machbarkeit geklärt und dokumentiert.",
        en_done="Feasibility clarified and documented."),

    "image_oversized": dict(
        level=2, role="agency", severity=4, approval=False,
        de_title="Bilddatei zu groß",
        en_title="Image file too large",
        de_task="Das Bild ist deutlich größer als nötig. In passender Auflösung neu speichern und ersetzen.",
        en_task="The image is far larger than needed. Re-save it at a suitable resolution and replace it.",
        de_why="Große Bilder sind auf Mobilgeräten der häufigste Grund für lange Ladezeiten.",
        en_why="Large images are the most common cause of slow loading on mobile.",
        de_done="Das Bild lädt in vertretbarer Größe.",
        en_done="The image loads at a reasonable size."),

    # ------------------------------------------------------------ level 3
    "orphan_page": dict(
        level=3, role="lead", severity=2, approval=True,
        de_title="Seite ohne interne Verlinkung",
        en_title="Page with no internal links",
        de_task="Auf diese Seite führt kein einziger Link von der eigenen Website. Entweder sinnvoll aus "
                "passenden Inhalten verlinken oder klären, ob die Seite noch gebraucht wird.",
        en_task="Not a single link on your own site points at this page. Either link to it from suitable "
                "content or clarify whether the page is still needed.",
        de_why="Was nicht verlinkt ist, wird kaum gefunden, weder von Besuchern noch von Google.",
        en_why="What is not linked is barely found, by visitors or search engines.",
        de_done="Die Seite ist aus dem Inhalt heraus erreichbar oder abgeschaltet.",
        en_done="The page is reachable from content or retired."),

    "top_page_underlinked": dict(
        level=3, role="lead", severity=2, approval=True,
        de_title="Wichtige Seite wird zu selten verlinkt",
        en_title="Important page is rarely linked",
        de_task="Diese Seite bringt viel Traffic, bekommt intern aber kaum Links. Aus thematisch passenden "
                "Inhalten heraus zusätzlich auf sie verlinken, bevorzugt aus dem Fließtext.",
        en_task="This page brings a lot of traffic but hardly gets internal links. Add links to it from "
                "topically related content, preferably from within body text.",
        de_why="Interne Links lenken Aufmerksamkeit und Rankingkraft dorthin, wo sie sich auszahlen.",
        en_why="Internal links steer attention and ranking strength to where it pays off.",
        de_done="Die Seite ist aus mehreren passenden Inhalten heraus verlinkt.",
        en_done="The page is linked from several related pieces of content."),

    "navigation_only": dict(
        level=3, role="lead", severity=3, approval=True,
        de_title="Seite nur über Navigation erreichbar",
        en_title="Page only reachable via navigation",
        de_task="Auf diese Seite führen ausschließlich Links aus Menü oder Fußzeile, kein einziger aus einem "
                "Text. Prüfen, aus welchen Inhalten heraus eine Verlinkung inhaltlich Sinn ergibt.",
        en_task="Only menu or footer links point at this page, none from within a text. Check which content "
                "could sensibly link to it.",
        de_why="Links aus dem Fließtext wiegen schwerer als Menülinks, weil sie inhaltlich begründet sind.",
        en_why="Links from body text count for more than menu links because they carry context.",
        de_done="Mindestens ein inhaltlich begründeter Textlink zeigt auf die Seite.",
        en_done="At least one contextual text link points at the page."),

    "deep_page": dict(
        level=3, role="agency", severity=3, approval=True,
        de_title="Wichtige Seite liegt zu tief",
        en_title="Important page sits too deep",
        de_task="Diese Seite ist von der Startseite aus erst über viele Klicks erreichbar. Prüfen, ob sie "
                "höher in die Struktur gehoben oder direkter verlinkt werden kann.",
        en_task="This page takes many clicks to reach from the homepage. Check whether it can be lifted in "
                "the structure or linked more directly.",
        de_why="Je tiefer eine Seite liegt, desto seltener wird sie besucht und neu bewertet.",
        en_why="The deeper a page sits, the less often it is visited and re-evaluated.",
        de_done="Die Seite ist in wenigen Klicks erreichbar.",
        en_done="The page is reachable within a few clicks."),

    "link_equity_leak": dict(
        level=3, role="lead", severity=3, approval=True,
        de_title="Interne Verlinkung zielt an den starken Seiten vorbei",
        en_title="Internal linking bypasses the strong pages",
        de_task="Ein großer Teil der internen Links führt auf Seiten ohne Sichtbarkeit, während die "
                "umsatzrelevanten Seiten wenig abbekommen. Verlinkungslogik überarbeiten.",
        en_task="A large share of internal links leads to pages without visibility while the commercially "
                "relevant pages get little. Rework the linking logic.",
        de_why="Interne Verlinkung ist das einzige Ranking-Signal, das vollständig in eigener Hand liegt.",
        en_why="Internal linking is the one ranking signal entirely under your own control.",
        de_done="Die Top-Seiten erhalten den größten Anteil der internen Links.",
        en_done="Top pages receive the largest share of internal links."),
}

# which roles exist and what they are called
ROLES = {
    "editor": dict(de="Redaktion", en="Editorial",
                   de_desc="Alles, was sich im Redaktionssystem am Inhalt einer Seite ändern lässt.",
                   en_desc="Everything that can be changed on a page inside the CMS."),
    "tech":   dict(de="Technik intern", en="Internal tech",
                   de_desc="Server, Statuscodes, Weiterleitungsregeln, Sitemap, Sprachauszeichnung.",
                   en_desc="Server, status codes, redirect rules, sitemap, language annotation."),
    "agency": dict(de="Agentur / Entwicklung", en="Agency / development",
                   de_desc="Vorlagen, Templates und systemische Fehler, die Entwicklungsarbeit brauchen.",
                   en_desc="Templates and system-level issues that require development work."),
    "lead":   dict(de="Projektleitung / SEO", en="Project lead / SEO",
                   de_desc="Entscheidungen, die vor der Umsetzung getroffen werden müssen.",
                   en_desc="Decisions that have to be made before implementation starts."),
}


def text(finding_id, field, lang):
    e = CATALOGUE[finding_id]
    return e.get(f"{lang}_{field}") or e.get(f"en_{field}") or ""


def for_level(level):
    return {k: v for k, v in CATALOGUE.items() if v["level"] <= level}


# why a proposal looks the way it does; shown next to it so it can be judged
REASONS = {
    "anchor_equals_title": dict(
        de="Linktext entspricht exakt dem Titel dieser Seite",
        en="Link text exactly matches this page's title"),
    "anchor_title_ambiguous": dict(
        de="mehrere Seiten tragen diesen Titel, die passendste wurde gewählt",
        en="several pages carry this title, the closest one was chosen"),
    "slug_same_section": dict(
        de="gleicher letzter Adressbaustein im selben Bereich, Linktext passt dazu",
        en="same final address segment in the same section, link text agrees"),
    "slug_contradicts_anchor": dict(
        de="gleicher Adressbaustein, aber der Linktext passt nicht dazu",
        en="same address segment, but the link text does not agree"),
    "slug_other_section": dict(
        de="gleicher Adressbaustein, aber in einem anderen Bereich",
        en="same address segment, but in a different section"),
    "anchor_similar_title": dict(
        de="Linktext ähnelt dem Titel dieser Seite",
        en="link text resembles this page's title"),
    "slug_ambiguous": dict(
        de="mehrere Seiten mit gleichem Adressbaustein, die wahrscheinlichste wurde gewählt",
        en="several pages share the address segment, the most likely one was chosen"),
    "anchor_overlap": dict(
        de="Linktext deckt sich weitgehend mit Titel und Adresse dieser Seite",
        en="link text largely overlaps this page's title and address"),
    "parent_section": dict(
        de="übergeordnete Seite dieses Bereichs, nur als Notlösung",
        en="parent page of this section, a stop-gap only"),
    "stale_target": dict(
        de="abgelaufene Veranstaltung oder altes Formular, Link entfällt ersatzlos",
        en="expired event or old form, the link is dropped without replacement"),
    "no_candidate": dict(
        de="im Crawl war keine passende Seite zu finden",
        en="no matching page was found in the crawl"),
}


def reason_text(key, lang):
    r = REASONS.get(key)
    return (r.get(lang) or r.get("en")) if r else ""
