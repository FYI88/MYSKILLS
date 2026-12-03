# From a use case or process description to an activity diagram

| In the text | In the diagram |
|---|---|
| First step / trigger | `start`, then the first action in the actor's lane |
| Each numbered step | one action (verb phrase), in the lane of whoever performs it |
| "if / otherwise" alternatives | `if (...) then (oui) ... else (non) ... endif`; label every branch |
| "while / until / repeat" | `while` or `repeat` loop with a guard |
| "at the same time / meanwhile" | `fork` ... `fork again` ... `end fork` |
| Alternative ending ("the user gives up") | extra `stop` in that branch |
| Actors and systems | swimlanes (`|Nom|`) |

Rules of thumb: one verb phrase per action; do not show UI detail; every decision covers all outcomes (add the else); every fork has a join.
