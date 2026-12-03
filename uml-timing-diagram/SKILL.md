---
name: uml-timing-diagram
description: Create, review, and fix UML timing diagrams (diagramme de temps, chronogramme) - lifelines whose state changes along an explicit time axis, with duration constraints, clocks and binary signals - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a timing diagram, a chronogram or waveform, state changes over precise time, timing constraints or deadlines in embedded or real-time systems, protocol timing, or says 'diagramme de temps' or 'chronogramme'. Also use to check timing constraints on a state machine.
---

# UML Timing Diagrams

A timing diagram shows **how the state of one or several objects changes over an explicit time axis**, including durations and deadlines. It is the diagram for real-time and embedded behaviour.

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

Use it when exact timing matters: response-time constraints, protocol handshakes, signals and clocks, hardware interactions.

## Modeling rules

- Each lifeline is a participant drawn as a horizontal track; time runs left to right.
- Choose the representation: `robust` (states as levels, best for few states), `concise` (states as bars, best for many), `binary` (0/1 signals), `clock` (periodic signal).
- State changes happen at an instant: `@100` then `Participant is Etat`. Use consistent time units across all lifelines.
- Express timing constraints with duration arrows (`A@t1 <-> @t2 : {150 ms}`) and mark causal messages between lifelines.
- State names must match the state machine of the object when one exists.
- Show only the time window that explains the behaviour.

## PlantUML syntax

```plantuml
@startuml
robust "Commande" as C
concise "Paiement" as P
binary "Alarme" as A
clock "Horloge" as clk with period 50
@0
C is Panier
P is Inactif
A is low
@100
C is Attente
@200
P is Autorisation
@350
C is Payee
P is Inactif
A is high
C@200 <-> @350 : {150 ms}
P@200 -> C@350 : accepte
@enduml
```

## Common mistakes

- Mixing time units, or states without a time stamp.
- State names that differ from the state machine of the same object.
- Using a timing diagram when only the order of messages matters (use a sequence diagram).
- Missing timing constraints: the point of the diagram is the durations and deadlines.
- Too many lifelines or too long a window, which makes changes unreadable.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
