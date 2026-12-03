---
name: uml-state-machine-diagram
description: Create, review, and fix UML state machine diagrams (diagramme d'etats-transitions, statechart) - states, transitions with event [guard] / action, entry/exit/do activities, composite states, concurrent regions, history, choice, fork/join - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a state diagram, the life cycle of an object (order, account, ticket), protocol or UI behaviour, a finite state machine, or says 'diagramme d etats', 'etats-transitions', 'automate'. Also use to critique or correct an existing state machine.
---

# UML State Machine Diagrams

A state machine diagram describes **the life cycle of one object (or of a system)**: the states it can be in and the events that move it from one state to another.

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

Use it when behaviour depends on history: orders, accounts, documents, connections, devices, UI screens. One state machine per class or per system; it complements the class diagram.

## Modeling rules

- A state is a condition that lasts for a while, named with an adjective or past participle ('Payee', 'En attente'), not an action.
- Transition label: `event [guard] / action`. All three parts are optional; a transition with no event fires when the source state's activity completes.
- One initial pseudo-state per region; final states are optional. Every state must be reachable and (unless final) have a way out.
- Guards on transitions leaving the same state for the same event must be mutually exclusive, so the machine stays deterministic.
- `entry / ...`, `exit / ...`, `do / ...` describe what happens on entering, leaving and while in a state.
- Composite states group sub-states; orthogonal regions (separated by a dashed line) run concurrently. History pseudo-states (`[H]`, `[H*]`) resume the last active sub-state. Choice, fork and join pseudo-states route transitions.

## PlantUML syntax

```plantuml
@startuml
[*] --> S1
S1 --> S2 : event [guard] / action
S2 --> [*]
S1 : entry / initialiser()
S1 : do / surveiller()
S1 : exit / nettoyer()
state Composite {
  [*] --> Sub1
  Sub1 --> Sub2 : e
}
state Concurrent {
  [*] --> A1
  ' separates orthogonal regions
  --
  [*] --> B1
}
state c <<choice>>
S1 --> c
c --> S2 : [x > 0]
c --> S3 : [else]
' history of Composite
S3 --> Composite[H] : reprise
' self transition
S1 --> S1 : evenement interne
@enduml
```

## Common mistakes

- States named as actions ('Payer') instead of conditions ('Payee').
- Transitions without a cause: no event and no completion semantics.
- Unreachable states, dead ends, or two transitions with the same event and overlapping guards.
- Putting every attribute value in its own state (state explosion): model only behaviour-relevant states.
- One giant machine for several objects: draw one per class.
- Forgetting the initial pseudo-state or leaving a composite state without an entry.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
- `references/from-lifecycle-text.md` - From a lifecycle description to a state machine.
