---
name: uml-diagram-chooser
description: Pick the right UML diagram and plan a set of diagrams. Use whenever the user asks for UML without naming a diagram type, asks which UML diagram to use for something, wants a complete UML modelling (analysis and design) of an application, project report or exercise, says "modélisation UML", "quels diagrammes UML", "diagrammes pour mon projet", or wants to convert one kind of diagram into another. It routes to the specific skills (uml-use-case-diagram, uml-class-diagram, uml-sequence-diagram, uml-activity-diagram, uml-state-machine-diagram, uml-component-diagram, uml-deployment-diagram, uml-object-diagram, uml-package-diagram, uml-communication-diagram, uml-interaction-overview-diagram, uml-timing-diagram, uml-composite-structure-diagram, uml-profile-diagram) and keeps the diagrams consistent with each other.
---

# Choosing UML diagrams

UML has 14 diagram types, each answering a different question. Pick by the question, not by habit, then hand off to the matching skill to draw it.

## 1. If the user named a diagram, or an exercise asks for specific ones
Do exactly what was asked. If an uploaded exercise says "diagramme de séquence", produce sequence diagrams (not a use case diagram plus extras) using `uml-sequence-diagram`. Offer related diagrams in one line at the end only if they would clearly help.

## 2. If the user did not name one, ask what they want to show
| The question to answer | Diagram | Skill |
|---|---|---|
| Who uses the system and for what goals? | Use case | `uml-use-case-diagram` |
| What are the things in the system and how are they related? | Class (domain or design) | `uml-class-diagram` |
| What does a concrete example of that structure look like? | Object | `uml-object-diagram` |
| In what order do objects exchange messages in one scenario? | Sequence | `uml-sequence-diagram` |
| Same, but emphasising who is linked to whom | Communication | `uml-communication-diagram` |
| What is the flow of a process or algorithm (decisions, parallel work)? | Activity | `uml-activity-diagram` |
| What states does one object go through during its life? | State machine | `uml-state-machine-diagram` |
| How do several interactions chain together in a big scenario? | Interaction overview | `uml-interaction-overview-diagram` |
| What exact timing or deadlines govern state changes? | Timing | `uml-timing-diagram` |
| What software modules exist and which interfaces connect them? | Component | `uml-component-diagram` |
| How is one component built internally (parts, ports)? | Composite structure | `uml-composite-structure-diagram` |
| How is the code organised into packages or layers? | Package | `uml-package-diagram` |
| Which hardware or servers run which artifacts? | Deployment | `uml-deployment-diagram` |
| How do I define custom stereotypes for a domain? | Profile | `uml-profile-diagram` |

If a request is ambiguous ("diagram of my login system"), choose the most likely type, say which and why in one line, and offer the alternative.

## 3. If the user wants "the UML" of a whole project
Propose this order and confirm scope before drawing everything (each diagram is its own deliverable):
1. **Use case diagram** - actors and scope; add a short textual description for the main use cases.
2. **Domain class diagram** - business concepts and relationships.
3. **Sequence diagrams** (and/or **activity diagrams**) for the key use cases: nominal scenario and alternatives.
4. **State machine** for objects with a real life cycle (order, account, ticket).
5. **Design level**: refined class diagram, **component** and **package** diagrams.
6. **Deployment diagram** for the infrastructure.
Skip diagram types that add nothing for this project; most reports need four to six, not fourteen.

## 4. Keep the set consistent
Names must match across diagrams: actors in the use case diagram become lifelines in sequence diagrams; messages are operations of classes in the class diagram; states match the status attribute of the class; components and packages map to the same modules. See `references/consistency.md` for the checklist and run through it before delivering a set.

## Hand-off
After choosing, follow the specific skill's workflow (model, write, render, check, deliver). If a needed skill is not installed, say so and fall back to PlantUML directly: write the `.puml`, render it with any available PlantUML, or give the source to paste into https://plantuml.com.

Reference: `references/diagram-guide.md` has a one-page description of all 14 diagram types.
