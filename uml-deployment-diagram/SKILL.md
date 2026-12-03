---
name: uml-deployment-diagram
description: Create, review, and fix UML deployment diagrams (diagramme de deploiement) - nodes, devices, execution environments, artifacts, communication paths and protocols - rendered to PNG/SVG with PlantUML. Use whenever the user asks for a deployment diagram, the physical architecture or infrastructure of a system (servers, database, client machines, network, cloud), where artifacts run on which hardware, or says 'diagramme de deploiement' or 'architecture physique'. Also use to critique or correct an existing deployment diagram.
---

# UML Deployment Diagrams

A deployment diagram shows the **physical architecture at run time**: the hardware and execution environments (nodes) and which software artifacts run on them.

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

Use it to document servers, client devices, networks and cloud services, and where each executable, library or database is installed.

## Modeling rules

- A **node** is a computational resource: a `<<device>>` (physical hardware) or an `<<execution environment>>` (OS, container, JVM, application server). Nodes can be nested.
- An **artifact** is a physical file deployed on a node (`.war`, `.jar`, executable, script, DB file). It *manifests* components; do not draw classes here.
- Communication paths between nodes are labelled with the protocol or technology (HTTPS, JDBC, MQTT, SSH).
- Show external services (payment gateway, mail provider) as nodes or clouds outside your own nodes.
- Keep one level of detail: hardware and environments, plus the main artifacts. Show replicated nodes explicitly if scalability matters.

## PlantUML syntax

```plantuml
@startuml
node "Poste client" <<device>> {
  artifact "Navigateur" as nav
}
node "Serveur applicatif" <<execution environment>> {
  artifact "librairie.war" as war
}
node "Serveur BD" <<device>> {
  database "PostgreSQL" as db
}
cloud "Paiement" as pay
nav --> war : HTTPS
war --> db : JDBC
war --> pay : API REST
@enduml
```

## Common mistakes

- Drawing software modules or classes instead of deployed artifacts.
- Unlabelled communication paths: always give the protocol.
- Mixing logical components and physical nodes in the same diagram.
- Forgetting the stereotype (`<<device>>`, `<<execution environment>>`) so nodes are ambiguous.
- Ignoring external systems the application depends on.

## Bundled files

- `assets/template.puml` - empty skeleton to fill in.
- `assets/example.puml` and `assets/example.png` - complete tested example (online bookshop, French labels) and its rendered preview.
- `assets/style.puml` - shared look applied by the render script (indigo palette, 150 dpi).
- `references/layout-tips.md` - fixes for tall, tangled or crowded layouts and for environment problems.
