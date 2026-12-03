# From a textual use case to a sequence diagram

Typical course exercise: a use case description (actor, preconditions, nominal scenario, alternatives) must become sequence diagrams.

## Mapping
| In the text | In the diagram |
|---|---|
| Main actor | actor lifeline, leftmost |
| "The system displays / proposes ..." | return message to the actor, from the interface lifeline (`afficher...`) |
| Actor step ("the user selects X") | message from the actor to the interface (`selectionnerX(id)`) |
| Data the system looks up | message interface -> controller/entity, with a dashed return carrying the result |
| Preconditions | note at the top, or an initial state in the first message's guard |
| Postconditions | the last returns / a closing note |
| Alternative `3.b)` ("if the user is interested ...") | `alt` branch with the guard `[intéressé]`, labelled with its number |
| "The system found no result" (2.a) / "several" (2.b) | `alt` ... `else` on the guard |
| "returns to step 1" | note "retour à l'étape 1", or a `loop` if repeatable |
| "navigates through the pages" | `loop` with a guard |

## Two diagrams are usually asked
1. **Nominal scenario only**: a straight top-to-bottom flow, no fragments.
2. **Complete use case**: the nominal flow plus every alternative as `alt` / `opt` / `loop`. Number branches like the text so the teacher can match them.

## Layers
Actor -> `:Site Web` (interface) -> `:Controleur` if the logic is non-trivial -> entities / `:Catalogue`. Add a `:Panier` or `:Paiement` lifeline only when the text involves it.

## Check before delivering
- Every step of the text appears as a message; nothing is invented that the text does not suggest (state assumptions in the reply).
- Every message is a plausible operation of its receiver; names match the class diagram if there is one.
- Every `alt` has guards; every synchronous call has a return.
