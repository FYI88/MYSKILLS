---
name: uml-activity-diagram
description: Create, review, and fix UML activity diagrams (diagramme d'activites) - actions, decisions and merges, fork/join parallelism, loops, swimlanes (partitions), start and end nodes - rendered to PNG/SVG with PlantUML. Use whenever the user asks for an activity diagram, a workflow, business process, algorithm flow, flowchart-like UML, or a use case scenario as a flow with decisions and parallel branches, or says 'diagramme d activites', 'workflow', 'processus metier'. Also use to critique or correct an existing activity diagram.
---

# UML Activity Diagrams

An activity diagram models **a flow of actions**: a business process, the logic of a use case or an algorithm, including decisions, loops and parallel branches.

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

Use it for workflows and use-case flows (with swimlanes to show who does what) or for the logic of an operation. It shows control flow, not messages between objects (that is the sequence diagram).

## Modeling rules

- Exactly one initial node (filled circle); one or more final nodes. Activity final ends the whole activity, flow final ends only one branch.
- Actions are verb phrases in rounded boxes ('Valider le panier'). Keep one level of detail per diagram.
- A **decision** (diamond) has guards on every outgoing edge, mutually exclusive and complete (include the else branch). Branches that rejoin use a **merge**.
- **Fork** splits into parallel flows and **join** synchronizes them: every fork needs its matching join.
- Swimlanes (partitions) assign responsibility: one lane per actor, system or department.
- Loops are drawn with a decision/merge pair (`while`, `repeat` in PlantUML).
- Object flows (data passed between actions) are optional; add them only when the data matters.

## PlantUML syntax

```plantuml
@startuml
' swimlane
|Client|
start
:Action;
|Systeme|
if (condition ?) then (oui)
  :Action A;
else (non)
  :Action B;
endif
fork
  :Branche 1;
fork again
  :Branche 2;
end fork
while (encore des elements ?) is (oui)
  :Traiter;
endwhile (non)
repeat
  :Essayer;
repeat while (echec ?) is (oui) not (non)
note right : remarque
' end of activity (or: end, kill, detach)
stop
@enduml
```

## Common mistakes

- Decision branches without guards, or guards that overlap or leave a case uncovered.
- A fork without a join (or a join used as a merge).
- Several start nodes, or branches that dead-end with no final node.
- Actions named as nouns or as vague steps ('Traitement').
- Using swimlanes inconsistently (an action sitting in two lanes) or mixing UI detail with business flow.
- Showing messages between objects: that belongs to a sequence diagram.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
- `references/from-use-case-text.md` - From a use case or process description to an activity diagram.
