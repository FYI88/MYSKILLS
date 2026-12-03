---
name: uml-use-case-diagram
description: Create, review, and fix UML use case diagrams (diagrammes de cas d'utilisation) - actors, use cases, system boundary, association, include, extend, generalization - and export them as SVG, PNG, or PlantUML. Make sure to use this skill whenever the user asks for a use case diagram, "cas d'utilisation", actors and their goals, a system's functional scope, or UML modelling of requirements for an app or project report, even if they only say "UML diagram", "diagramme UML", or just describe who does what in a system. Also use it to critique or correct an existing use case diagram or to turn a requirements description into one.
---

# UML Use Case Diagrams

A use case diagram shows **who** (actors) uses **what** (use cases) of a system, drawn inside a system boundary. It describes functional scope, not flow or implementation. This skill turns a description of a system into a correct, readable diagram: it models first, then renders with a bundled script so the notation is always valid.

## Workflow

1. **Understand the system.** Identify the system boundary, the actors, and each actor's goals. If the user's description is thin, make sensible assumptions and state them in one line rather than interrogating them; ask a single question only if the system itself is unclear.
2. **Model it** using the rules in `references/notation.md` (read it when relations, granularity, or naming are not obvious). The points that most often go wrong:
   - Use cases are goals named as short verb phrases ("Reserve a seat"), not UI steps or functions ("Click button", "Database").
   - Actors are roles, outside the system. External systems (payment gateway, maps API) are actors too (`"kind": "system"`).
   - Actors link only to use cases. Two actors relate only by generalization; two use cases only by include / extend / generalization.
   - `include` = mandatory shared behaviour (base -> included). `extend` = optional or conditional behaviour (extension -> base). Direction matters, see "Spec" below.
3. **Write a JSON spec** (format below) and save it, e.g. `/home/claude/diagram.json`.
4. **Render** with the bundled script (it lives in `scripts/` next to this file):
   ```bash
   python scripts/render_usecase.py diagram.json -o /mnt/user-data/outputs/<name>.svg --png --plantuml /mnt/user-data/outputs/<name>.puml
   ```
   The script validates first and prints warnings/errors (unreachable use cases, actor-actor associations, include cycles...). Fix errors; treat warnings as review comments.
5. **Look at the PNG** with the `view` tool before delivering. If something is cramped or confusing, adjust the spec (rename, merge, reorder, split into two diagrams) rather than fighting the layout. Beyond ~20 use cases, split by subsystem.
6. **Deliver** the SVG and PNG (plus `.puml` if they use PlantUML) with `present_files`, then a short summary: actors, the main use cases, and any assumption made. Offer a textual description of a key use case (nominal scenario, alternatives, preconditions) - see `references/notation.md`.

Write diagram labels in the user's language (French for a French-speaking user, etc.). The keywords `«include»`, `«extend»`, `«system»` stay as they are, as UML defines them.

If code execution is unavailable, write PlantUML source directly and tell the user it can be pasted into plantuml.com or a PlantUML plugin:
```
@startuml
left to right direction
actor "Member" as member
rectangle "Library System" {
  usecase "Borrow a book" as borrow
  usecase "Authenticate" as auth
}
member -- borrow
borrow .> auth : <<include>>
@enduml
```

## Spec

```json
{
  "title": "optional heading above the diagram",
  "system": "Name of the system (drawn on the boundary)",
  "actors": [
    {"id": "member", "name": "Member"},
    {"id": "pay", "name": "Payment Gateway", "kind": "system", "side": "right"}
  ],
  "use_cases": [
    {"id": "borrow", "name": "Borrow a book"},
    {"id": "auth", "name": "Authenticate"}
  ],
  "relations": [
    {"from": "member", "to": "borrow"},
    {"from": "borrow", "to": "auth", "type": "include"},
    {"from": "remind", "to": "return", "type": "extend"},
    {"from": "admin", "to": "user", "type": "generalization"}
  ]
}
```

- `actors[].kind`: `person` (stick figure, default) or `system` (box with `«system»`). `side`: `left` (default) or `right`; put secondary/external actors on the right so primary actors stay on the left.
- `relations[].type`: `association` (default, actor - use case, either order), `include`, `extend`, `generalization` (child -> parent; actor-actor or use case-use case). Optional `label` overrides the text on a line.
- **Direction**: `include` goes **from the base use case to the included one**. `extend` goes **from the extending use case to the base one** (the arrow points at the base). `generalization` goes from child to parent.
- Ids are plain strings; names may contain `\n` for a manual line break and any Unicode (accents are fine).

Example specs: `assets/example-library.json` (English, with a system actor) and `assets/example-covoiturage-fr.json` (French, with actor and use case generalization).

## Script options

`--check` validates only. `--max-rows N` sets how many use cases stack in one column before wrapping into staggered sub-columns (default 12). Layout is automatic: use cases tied to actors sit nearest them, included/extending ones further right, and edges route around other shapes.
