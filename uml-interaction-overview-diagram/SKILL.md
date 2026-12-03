---
name: uml-interaction-overview-diagram
description: Create, review, and fix UML interaction overview diagrams (diagramme de vue d'ensemble des interactions) - an activity-style flow whose nodes are whole interactions (sequence diagrams referenced with ref), with decisions, forks and joins - rendered to PNG/SVG with PlantUML. Use whenever the user asks for an interaction overview diagram, a high-level map of how several sequence diagrams chain together for a use case or process, or says 'vue d ensemble des interactions' or 'diagramme global d interaction'.
---

# UML Interaction Overview Diagrams

An interaction overview diagram is an **activity diagram whose nodes are interactions**. It gives the big picture of a use case or process: in what order and under what conditions the detailed sequence diagrams run.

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

Use it above a set of sequence diagrams: it shows the control flow between them (decisions, parallel parts, loops) without repeating their detail. PlantUML has no native version, so each interaction is drawn as an action node labelled `ref` / `sd`.

## Modeling rules

- Use the control-flow notation of activity diagrams: initial node, decisions with guards, merges, fork/join, final node.
- Each node is either an **interaction occurrence** (`ref` to a named sequence diagram) or an inline interaction; label the node with the name of the diagram it refers to.
- Keep the referenced diagrams consistent: every `ref` name must exist as a sequence diagram (or be planned as one).
- Guards on decisions are mutually exclusive and complete, as in any activity diagram.
- Show only control flow: no messages between objects at this level.
- Colour or style `ref` nodes the same way so they stand out from ordinary actions.

## PlantUML syntax

```plantuml
@startuml
start
' interaction occurrence
#LightYellow:ref\nRecherche rapide;
if (Resultat trouve ?) then (oui)
  #LightYellow:ref\nConsulter la fiche;
  fork
    #LightYellow:ref\nAjouter au panier;
  fork again
    #LightYellow:ref\nAfficher recommandations;
  end fork
else (non)
  #LightYellow:ref\nRecherche avancee;
endif
stop
@enduml
```

## Common mistakes

- Putting object-to-object messages in the overview instead of referencing a sequence diagram.
- `ref` nodes that point to diagrams that do not exist.
- Decisions without guards, or forks without joins.
- Too much detail: if a node needs many steps, it is a sequence diagram of its own.
- Using it where a simple activity diagram would do.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
