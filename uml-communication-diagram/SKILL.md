---
name: uml-communication-diagram
description: Create, review, and fix UML communication diagrams (diagramme de communication, formerly collaboration diagram) - objects connected by links, with messages numbered in decimal order such as 1, 1.1, 1.2, 2 - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a communication or collaboration diagram, an interaction diagram that emphasises which objects are linked rather than time order, numbered messages between objects, or says 'diagramme de communication' or 'diagramme de collaboration'. Also use to convert a sequence diagram into a communication diagram.
---

# UML Communication Diagrams

A communication diagram shows the **same interactions as a sequence diagram, but organised by structure**: objects are laid out freely, connected by links, and the order of messages is given by sequence numbers.

## Workflow

1. **Understand the request.** Identify what the diagram must show. If the user uploaded a document (course exercise, specification, use case description), read it first and build the diagram from its content, not from a generic example. If the description is thin, make sensible assumptions and state them in one line; ask a single question only if the subject itself is unclear. If the user pasted an existing diagram or code to review, check it against "Common mistakes" below and list problems before redrawing. If the user did not say which diagram they need, use the `uml-diagram-chooser` skill first.
2. **Model it** following the rules below. Choose names in the user's language (French for a French-speaking user); UML keywords and stereotypes stay as UML defines them.
3. **Write PlantUML** to `/home/claude/<name>.puml` (UTF-8, accents are fine, `@startuml` ... `@enduml`). Start from `assets/template.puml` (empty skeleton with TODO markers) or `assets/example.puml` (complete example, preview in `assets/example.png`), and use the syntax section below as a reference. Comments go on their own line starting with `'` (never after code).
4. **Render** with the bundled script (in `scripts/` next to this file):
   ```bash
   python scripts/render_puml.py /home/claude/<name>.puml -o /mnt/user-data/outputs --format png svg
   ```
   It needs Java. The shared look in `assets/style.puml` is applied automatically (`--no-theme` turns it off). The PlantUML jar is taken from `assets/plantuml*.jar` if present (offline use), else downloaded once from GitHub. On a syntax error it prints the line number of your file: fix it and rerun.
5. **Look at the PNG** with the `view` tool. If the layout is poor (too tall, tangled lines), read `references/layout-tips.md`; if it is cramped or confusing, simplify (split the diagram, rename, drop detail) rather than adding more.
6. **Deliver** the PNG and the `.puml` (and SVG if useful) with `present_files`, then a short summary of what the diagram shows and any assumption made.

If Java or network access is unavailable, deliver the `.puml` source only and tell the user it can be pasted into https://plantuml.com or any PlantUML plugin.

## What it is for

Prefer it over a sequence diagram when the question is *who is connected to whom* rather than *exactly when*. PlantUML has no native communication diagram, so the skill draws it as an object diagram whose link labels carry the numbered messages.

## Modeling rules

- Participants are objects (`:Classe` or `obj:Classe`) laid out freely; draw a link between every pair that exchanges messages.
- Each message is written on its link with a **sequence number**: `1:`, `2:`, nested calls use decimal numbering (`1.1:`, `1.2:`), parallel branches use letters (`1a:`, `1b:`).
- Draw **one link per pair of objects** and list all its messages in the link label, one per line in number order. Show direction with an arrow at the end of each line: `->` means from the first-declared object to the second, `<-` the reverse. (Separate PlantUML arrows for each message pile their labels on top of each other.)
- Number messages in the order of the scenario; a call made while handling message 1 is 1.1, 1.2, and so on.
- Return values can be written inside the message (`1.2: liste := rechercher(mots)`) instead of separate return arrows.
- Every link must correspond to an association in the class diagram; messages are operations of the receiving object.
- Keep a conditional or iterated message readable with `[guard]` or `*[i = 1..n]` before the name.

## PlantUML syntax

```plantuml
@startuml
object ":Internaute" as I
object ":Site Web" as S
object ":Catalogue" as C
I -- S : "1: lancerRecherche(mots) ->\n2: afficherResultats(liste) <-"
S -- C : "1.1: liste := rechercher(mots) ->\n3.1 [selection]: fiche := getFiche(id) ->"
@enduml
```

## Common mistakes

- Missing or inconsistent sequence numbers (jumping from 1 to 3, or flat numbers where nesting is needed).
- Arrows without direction, so the caller is ambiguous; or one PlantUML arrow per message, which makes labels overlap.
- Links drawn between objects whose classes are not associated.
- Treating it as a time diagram: order comes from the numbers, not from position.
- Cramming a long scenario into one diagram; use a sequence diagram for long flows.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
