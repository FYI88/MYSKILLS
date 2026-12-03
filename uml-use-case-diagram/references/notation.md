# UML use case notation - quick reference

## Elements
- **System boundary**: rectangle labelled with the system name. Use cases inside, actors outside.
- **Actor**: a role played by someone or something outside the system (a person type, an external system, a device, a timer). Name it with a noun ("Student", "Payment Gateway"), never a person's name or a job title that is not a role.
  - *Primary* actor: starts the use case to reach a goal (left side). *Secondary* actor: supports the system (payment service, SMS gateway), usually right side.
- **Use case**: an ellipse naming a goal that gives the actor an observable result. Verb + object: "Place an order", "Reset password". Too small (a single click, "Enter name") or too big ("Manage everything") are both wrong.

## Relationships
| Relation | Notation | Meaning | Direction |
|---|---|---|---|
| Association | plain line | actor takes part in the use case | actor - use case |
| Include | dashed arrow `«include»` | base **always** runs the included behaviour; use it to factor out shared steps | base -> included |
| Extend | dashed arrow `«extend»` | optional / conditional behaviour added to the base under a condition | extension -> base |
| Generalization (use case) | solid line, hollow triangle | child specialises parent ("Pay by card" -> "Pay") | child -> parent |
| Generalization (actor) | solid line, hollow triangle | child actor can do everything the parent can ("Admin" -> "User") | child -> parent |

### include vs extend - the test
- Would the base use case be **incomplete** without it? -> `include` (e.g. "Checkout" includes "Authenticate").
- Is it an **optional or conditional** addition the base does not depend on? -> `extend` (e.g. "Send overdue reminder" extends "Return a book", condition: book is late).
- If you only want to split a long use case into pieces, do not: use cases are not functional decomposition.

## Common mistakes to flag when reviewing
1. Association between two actors, or between two use cases.
2. `include`/`extend` arrow reversed (the single most common error).
3. Use cases that are UI actions or system internals ("Open form", "Save to database").
4. Actors that are not roles (a named individual) or that sit inside the boundary.
5. A use case with no actor, or an actor with no use case.
6. Using `extend` for mandatory steps, or `include` for optional ones.
7. Cycles of `include`.
8. Diagram that tries to be a flowchart (ordering, decisions). Sequence belongs in the use case description or an activity/sequence diagram.
9. More than ~20 use cases on one diagram: split by subsystem or by actor.

## Textual use case description (offer after the diagram)
Many courses and reports expect one table per important use case:
- **Name**, **Goal**, **Primary actor**, **Secondary actors**
- **Preconditions** / **Postconditions** (success guarantee)
- **Nominal scenario** (numbered steps: actor action / system response)
- **Alternative flows** and **Exceptions** (reference the nominal step number, e.g. "3a. Card declined")
- **Included / extending use cases**
