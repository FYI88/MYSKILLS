---
name: uml-package-diagram
description: Create, review, and fix UML package diagrams (diagramme de packages) - packages, nesting, dependencies such as import, access and merge, layered architecture and module organization - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a package diagram, how a system or codebase is organised into packages, modules or layers, dependencies between packages, or says 'diagramme de packages' or 'organisation en couches'. Also use to critique or correct an existing package diagram, for example to spot cyclic dependencies.
---

# UML Package Diagrams

A package diagram shows **how a model or codebase is organised** into packages (namespaces) and the dependencies between them.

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

Use it to present layers (presentation, business, persistence), module boundaries, and to check that dependencies flow in one direction.

## Modeling rules

- A package groups related elements (classes, components, other packages) under one name; packages can be nested.
- Dependencies are dashed arrows from the dependent package to the one it depends on, labelled with a keyword: `<<import>>` (public elements merged into the namespace), `<<access>>` (private import), `<<merge>>`.
- Aim for high cohesion inside a package and low coupling between packages.
- Dependencies should be acyclic and follow the layering (presentation to business to persistence); a cycle is a design smell to fix.
- Show only package-level dependencies, not individual class links; list key classes inside a package only if it helps.

## PlantUML syntax

```plantuml
@startuml
package "Presentation" as pres {
}
package "Metier" as met {
  package "Catalogue" as cat {
  }
  package "Commandes" as cmd {
  }
}
package "Persistance" as per {
}
pres ..> met : <<import>>
cmd ..> cat : <<access>>
met ..> per : <<use>>
@enduml
```

## Common mistakes

- Cyclic dependencies between packages.
- Dependencies pointing the wrong way (lower layer depending on a higher one).
- Arrows with no keyword where the kind of dependency matters.
- Packages used as folders with no cohesion ('Utils', 'Misc').
- Drawing class-level relationships inside a package diagram.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
