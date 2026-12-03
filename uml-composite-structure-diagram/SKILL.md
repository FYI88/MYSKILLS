---
name: uml-composite-structure-diagram
description: Create, review, and fix UML composite structure diagrams (diagramme de structure composite) - the internal structure of a class or component as parts, ports, interfaces and connectors, nested inside the owner - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a composite structure diagram, the internal architecture of a class or component showing its parts and how they collaborate, ports and connectors inside a subsystem, or says 'diagramme de structure composite' or 'structure interne'.
---

# UML Composite Structure Diagrams

A composite structure diagram opens a class or component and shows its **internal structure**: the parts it is made of, the ports through which it communicates, and the connectors that wire parts together.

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

Use it to explain how a complex element is built from collaborating parts at run time, one level below a class or component diagram. PlantUML has no dedicated type, so the skill draws it as a nested component diagram with ports.

## Modeling rules

- The owner (class or component) is a large box; its **parts** are boxes nested inside, named `partName : Type`.
- **Ports** sit on the border of the owner (or of a part) and are the only access points; external connections attach to ports, not to inner parts directly.
- **Connectors** link parts to parts, or a port to a part (delegation); label them with the role or the exchanged data.
- Provided and required interfaces can be attached to ports as in a component diagram.
- Multiplicity of a part can be shown (`items : Ligne [0..*]`); parts exist only inside an instance of the owner.
- Keep one owner per diagram and show only the structure that matters.

## PlantUML syntax

```plantuml
@startuml
component "Service Commande" as sc {
  portin "demande" as pin
  portout "paiement" as pout
  component "gp : GestionnairePanier" as gp
  component "cp : CalculateurPrix" as cp
  gp --> cp : tarif
}
pin --> gp
cp --> pout
@enduml
```

## Common mistakes

- Connecting external elements straight to inner parts, bypassing ports.
- Confusing it with a component diagram: here the parts live inside one owner.
- Parts with no name or type, and connectors with no meaning.
- Showing several owners and their parts at once, producing an unreadable diagram.
- Showing inheritance or static associations: those belong to the class diagram.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
