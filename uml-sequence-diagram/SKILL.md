---
name: uml-sequence-diagram
description: Create, review, and fix UML sequence diagrams (diagramme de sequence) - lifelines, synchronous and asynchronous messages, returns, activation bars, object creation and destruction, combined fragments (alt, opt, loop, par, ref) - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a sequence diagram, a scenario or interaction between actor, interface and objects over time, the dynamic model of a use case (scenario nominal, alternatives), or says 'diagramme de sequence'. Also use to critique or correct an existing sequence diagram or to turn a textual use case description into one.
---

# UML Sequence Diagrams

A sequence diagram shows **how objects interact over time** to realize one scenario: who sends which message to whom, in which order. Time flows from top to bottom.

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

Typically derived from a textual use case: the nominal scenario first, then alternatives and exceptions with combined fragments. One diagram = one scenario or one use case.

## Modeling rules

- Participants are instances (`:Classe` or `obj:Classe`) or actors, placed left to right in the order they first act: actor, then interface (IHM / Site), then controller, then entities.
- A message is a call of an **operation of the receiving object**: name it like the operation (`rechercher(motsCles)`), not like a UI gesture. Synchronous call = solid arrow with filled head, reply = dashed arrow, asynchronous = open head.
- Show activation bars for the time an object is busy. Return messages are dashed and carry the returned value.
- Use combined fragments for control flow: `alt` (if / else, with guards in brackets), `opt` (if without else), `loop`, `par`, `break`, `ref` (refer to another diagram). Map each alternative of the use case (1.a, 2.b ...) to a branch.
- Create objects with a message to the new lifeline's head (`create`) and end them with `destroy`.
- Keep it to about six participants; split into several diagrams or use `ref` when it grows.

## PlantUML syntax

```plantuml
@startuml
autonumber
actor ":Internaute" as I
participant ":Site Web" as S
participant ":Catalogue" as C
database ":BD" as DB
' synchronous call
I -> S : message(args)
' return (dashed)
S --> I : valeur de retour
' asynchronous
S ->> C : notification
' self message
S -> S : auto-appel
activate S
deactivate S
create participant ":Nouveau"
S -> ":Nouveau" : <<create>>
destroy ":Nouveau"
alt condition
  I -> S : a()
else sinon
  I -> S : b()
end
opt condition
  S -> C : c()
end
loop tant que ...
  I -> S : suivant()
end
par
  S -> C : x()
else
  S -> DB : y()
end
ref over I, S : AutreDiagramme
note right of S : remarque
== Section ==
@enduml
```

## Common mistakes

- Arrows drawn in the wrong direction, or missing replies for synchronous calls.
- Messages that are UI steps ('click button') or that do not exist as operations on the receiver.
- Several scenarios mixed on one lifeline set without alt/opt fragments.
- More than ~6 participants or an actor placed in the middle of the diagram.
- Loops and conditions with no guard text; activation bars that do not match the calls.
- Using a sequence diagram to show the algorithm inside one object (use an activity diagram).

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
- `references/from-use-case-text.md` - From a textual use case to a sequence diagram.
