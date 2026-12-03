# PlantUML layout tips (when a diagram renders but looks bad)

PlantUML lays diagrams out automatically (Graphviz). Nudge it instead of rewriting the diagram.

## Direction and size
- `left to right direction` - turns a tall diagram into a wide one (class, component, package, object, use case). Try it first when the image is much taller than wide.
- `top to bottom direction` is the default.
- `skinparam nodesep 40` / `skinparam ranksep 60` - horizontal / vertical spacing between elements (smaller = more compact).
- `scale 0.8` or `scale 1200 width` - shrink a big diagram; do not use it to hide an overcrowded diagram.

## Controlling order
- `A -[hidden]-> B` - invisible link that forces B below/after A.
- `together { class A  class B }` - keep elements side by side.
- Arrow length changes placement: `A -> B` is a short/horizontal hint, `A --> B` goes down, `A ---> B` makes the gap longer. Explicit directions also work: `A -up-> B`, `A -left-> B`.

## Cleaner lines
- `skinparam linetype ortho` - right-angle lines (tidy for class and component diagrams; labels may sit further from lines).
- `skinparam linetype polyline` - straight segments.
- Break long labels with `\n`.

## When it is just too big
- Split by subdomain or by actor and mention the other diagrams in a note; PlantUML diagrams beyond ~15 boxes are hard to read.
- Show key attributes only, or `hide members` / `hide empty members` on secondary classes.
- Use `newpage` to split a long sequence diagram across pages.

## Environment problems
- No Graphviz (`dot`) installed: add `!pragma layout smetana` as the first line after `@startuml` (built-in layout engine, slightly different look).
- Syntax error: the renderer prints `Error line N`; fix that line (trailing `'` comments are not allowed, comments go on their own line).
- Special characters: accents and French punctuation are fine; avoid unescaped `<` `>` inside labels outside of `<<stereotypes>>`.
- The shared theme (`assets/style.puml`) is added automatically; pass `--no-theme` to the render script to see the default PlantUML look, or override any `skinparam` in the diagram itself (later lines win).
