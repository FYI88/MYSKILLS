---
name: uml-object-diagram
description: Create, review, and fix UML object diagrams (diagramme d'objets) - instances with attribute values and the links between them, as a snapshot of a system at one moment - rendered to PNG/SVG with PlantUML. Use whenever the user asks for an object diagram, an instance diagram, an example or snapshot of a class diagram with concrete values, a test or validation case for a model, or says 'diagramme d objets' or 'instanciation d un diagramme de classes'. Also use to check that a class diagram's multiplicities and associations hold on a concrete example.
---

# UML Object Diagrams

An object diagram is **a snapshot**: concrete instances of classes, with real attribute values, and the links between them at a given moment. It illustrates or validates a class diagram.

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

Use it to explain a class diagram with a concrete example, or to test whether the model's multiplicities and constraints allow a real situation.

## Modeling rules

- An instance is written `name : Class` (underlined in strict UML); an anonymous instance is `: Class`. Show only the attributes that matter, with concrete values.
- A link is an instance of an association: draw it only if the association exists in the class diagram, and respect its multiplicities.
- No multiplicities, no operations and no inheritance arrows in an object diagram: each instance has one concrete class.
- Show a coherent state at one moment in time; for another moment draw another diagram.
- Keep it small: three to eight objects usually illustrate the point.

## PlantUML syntax

```plantuml
@startuml
object "c1 : Client" as c1 {
  nom = "Dupont"
}
object "cmd1 : Commande" as cmd1 {
  date = 2025-12-16
  statut = PAYEE
}
object ": LigneCommande" as l1 {
  quantite = 2
}
c1 --> cmd1 : passe
cmd1 *-- l1
@enduml
```

## Common mistakes

- Links that do not correspond to any association in the class diagram, or that break its multiplicities.
- Drawing multiplicities or generalization arrows on instances.
- Abstract classes instantiated directly.
- Attribute values of the wrong type, or inconsistent values across objects.
- Trying to show the whole system instead of one representative snapshot.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
