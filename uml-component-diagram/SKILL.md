---
name: uml-component-diagram
description: Create, review, and fix UML component diagrams (diagramme de composants) - components, provided and required interfaces (ball and socket), ports, assembly connectors, subsystems and dependencies - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a component diagram, the software architecture of a system in modules or services, the interfaces between modules, a microservices or layered architecture view, or says 'diagramme de composants' or 'architecture logicielle UML'. Also use to critique or correct an existing component diagram.
---

# UML Component Diagrams

A component diagram shows the **modular architecture** of a system: replaceable software parts (components), the interfaces they provide and require, and how they are wired together.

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

Use it for the logical architecture (modules, services, layers). Hardware and servers belong in a deployment diagram; classes inside a component belong in a class diagram.

## Modeling rules

- A component is a modular, replaceable unit with a well-defined interface; name it with a noun ('Service Catalogue').
- A **provided interface** (lollipop) is what the component offers; a **required interface** (socket) is what it needs. An assembly connector plugs a socket into a lollipop.
- Components should depend on each other **through interfaces**, not directly; this makes dependencies explicit and replaceable.
- Ports group interfaces on the boundary of a component; use them when a component has several distinct access points.
- Group components in packages / layers (Front, Back, Data). Keep the dependency direction one-way between layers and avoid cycles.
- Show external systems (payment, mail) as components or nodes outside your system boundary.

## PlantUML syntax

```plantuml
@startuml
skinparam componentStyle uml2
package "Back" {
  [Service Catalogue] as cat
  [Service Panier] as pan
}
[Application Web] as web
database "Base Ouvrages" as db
' interface
() "IRecherche" as ir
' provided interface (lollipop)
cat -() ir
' required interface (socket)
web --( ir
' plain dependency
pan ..> cat : <<use>>
cat --> db
component "Composite" as comp {
  portin "p1"
  portout "p2"
}
@enduml
```

## Common mistakes

- Using components as classes, or drawing every class as a component.
- Direct component-to-component arrows with no interface, hiding what is exchanged.
- Mixing physical elements (servers, machines) into a logical component diagram.
- Cyclic dependencies between components or between layers.
- Interfaces without a name, or required interfaces with no matching provider.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
