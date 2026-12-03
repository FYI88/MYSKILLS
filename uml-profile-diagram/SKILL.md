---
name: uml-profile-diagram
description: Create, review, and fix UML profile diagrams (diagramme de profils) - stereotypes, metaclasses, extension relationships and tagged values used to adapt UML to a domain or platform - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a profile diagram, a UML profile, how to define custom stereotypes such as Entity, Service or Column and which UML metaclasses they extend, MOF or metamodel extension, or says 'diagramme de profils' or 'profil UML'.
---

# UML Profile Diagrams

A profile diagram defines a **UML profile**: a lightweight extension of UML for a domain or platform, made of stereotypes, tagged values and constraints that extend existing UML metaclasses.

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

Use it to document custom stereotypes (for example `<<Entity>>`, `<<Service>>`) and exactly which UML elements each can be applied to. It is a metamodel-level diagram, not a model of an application.

## Modeling rules

- A **metaclass** is an existing UML element type (Class, Property, Association...) shown with `<<metaclass>>`; do not redefine it.
- A **stereotype** is a class with `<<stereotype>>`; its attributes are **tagged values** (properties set when the stereotype is applied).
- An **extension** (a solid arrow with a filled triangle, labelled `<<extends>>`, pointing from the stereotype to the metaclass) says which UML elements the stereotype can be applied to.
- Stereotypes can specialise other stereotypes; constraints (OCL or text) restrict how a stereotype may be used.
- Wrap everything in a `<<profile>>` package named after the profile. PlantUML draws the extension arrow with a hollow head; UML specifies a filled one, so mention this if the user needs strict notation (or colour the arrow).
- Keep it minimal: only stereotypes that carry real meaning for the domain.

## PlantUML syntax

```plantuml
@startuml
package "ProfilPersistance" <<profile>> {
  class Class <<metaclass>>
  class Property <<metaclass>>
  class Entity <<stereotype>> {
    +tableName : String
  }
  class Column <<stereotype>> {
    +nullable : boolean
  }
  Entity --|> Class : <<extends>>
  Column --|> Property : <<extends>>
}
note right of Entity : {tableName non vide}
@enduml
```

## Common mistakes

- Using the profile diagram to model application classes (that is a class diagram).
- Forgetting the extension arrows, so nobody knows what a stereotype can be applied to.
- Redefining a metaclass instead of extending it.
- Stereotypes with no tagged values and no constraint that add no meaning beyond a label.
- Missing the `<<profile>>` package wrapper.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
