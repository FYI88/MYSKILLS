# From a lifecycle description to a state machine

1. List the **situations** the object can be in ("in the cart", "awaiting payment", "paid", "cancelled"): these are states. Name them as conditions.
2. List the **events** that make it change (method calls, user actions, messages, timeouts: `after(24 h)`): these label the transitions.
3. For each state ask: which events can occur here, with which conditions, and what happens (action)? That gives `event [guard] / action`.
4. Identify the **start** (initial transition) and the **end** (final state), if any.
5. Group states that share exits or evolve in phases into a **composite state**; use orthogonal regions only for truly independent aspects.
6. **Check**: every state reachable; every non-final state has an exit; guards of one event are exclusive; state names agree with the class diagram's status attribute (enum) if there is one.
