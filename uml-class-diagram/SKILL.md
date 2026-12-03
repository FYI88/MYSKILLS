---
name: uml-class-diagram
description: Create, review, and fix UML class diagrams (diagramme de classes) - classes, attributes, operations, visibility, associations with multiplicities, aggregation, composition, inheritance, interfaces, abstract classes, enums, association classes - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a class diagram, a domain model (modele de domaine), an object-oriented design, or wants to turn requirements, an ER diagram/MCD or a database schema into classes, even if they only say 'UML' or 'diagramme de classes'. Also use to critique or correct an existing class diagram.
---

# UML Class Diagrams

A class diagram shows the **static structure** of a system: its classes, their attributes and operations, and the relationships between them. It is the backbone UML diagram; sequence, state and object diagrams all refer to it.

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

Use it for a domain model (business concepts, no technical detail) or a design model (types, visibility, operations, interfaces). Decide which level the user wants; default to a domain model with key attributes and only the operations that matter.

## Modeling rules

- A class name is a singular noun in PascalCase. Compartments: name / attributes / operations. Visibility: `+` public, `-` private, `#` protected, `~` package. Attribute form `name : Type [mult] = default`; operation form `name(p : Type) : Return`.
- Always give **multiplicities on both ends** of an association (`1`, `0..1`, `*`, `1..*`, `2..5`). Add an association name or role names when the meaning is not obvious. Use a navigability arrow only when the association is one-directional.
- An attribute whose type is another domain class is an **association**, not an attribute. Never add foreign-key attributes.
- Generalization (hollow triangle, toward the parent) means *is-a* and must hold for the whole lifetime of the object; do not use it just to share code. Abstract classes in italics (`abstract class`), interfaces with `<<interface>>`, realization is a dashed line with a hollow triangle.
- Aggregation (hollow diamond) is a weak whole-part link; composition (filled diamond) means the parts cannot outlive the whole and the whole-side multiplicity is at most 1. When unsure, use a plain association.
- If a relationship carries its own data (typically many-to-many), use an **association class** attached by a dotted line.
- Coming from an ER model / MCD: entities become classes, many-to-many associations with attributes become association classes, foreign keys become associations.

## PlantUML syntax

```plantuml
@startuml
hide empty members
' print + - # instead of icons
skinparam classAttributeIconSize 0
abstract class A
interface I
enum E {
  VAL1
  VAL2
}
class C {
  - attr : Type
  + {static} count : int
  + op(p : Type) : Ret
}
' generalization (C is-a A)
A <|-- C
' realization
I <|.. C
' composition
C "1" *-- "0..*" D : contient >
' aggregation
C "1" o-- "*" F
' navigable association
C "*" --> "1" G : utilise >
' dependency
C ..> H
' association class
(C, G) .. AssocClass
note right of C : texte
package "Nom" {
}
@enduml
```

## Common mistakes

- Missing multiplicities, or an association with no meaning (no name, no roles).
- Composition used for everything; aggregation used as if it carried semantics.
- Inheritance used for code reuse or for roles that change over time (a Client who becomes an Employee).
- Attributes that duplicate associations or foreign keys; plural or verb class names.
- Getters/setters and technical classes cluttering a domain model; a 'God class' holding everything.
- Bidirectional navigability everywhere, or redundant associations that can be derived from others.
- A diagram too big to read: split by subdomain and show key attributes only.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
- `references/from-requirements.md` - From requirements to a class diagram.
