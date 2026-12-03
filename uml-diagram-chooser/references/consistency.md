# Consistency checklist across a set of UML diagrams

Before delivering several diagrams for the same system, check:

- **Actors**: every actor in the use case diagram appears as an actor lifeline (sequence) or lane (activity) where relevant; no new actor appears out of nowhere.
- **Use cases**: every use case has at least one behaviour diagram (sequence or activity) or a textual description; every sequence diagram corresponds to a use case or scenario.
- **Classes**: every object/lifeline in a sequence, communication or object diagram is an instance of a class in the class diagram (boundary/controller classes may be added at design level).
- **Operations**: every message is an operation of the receiving class; add missing operations to the class diagram.
- **Associations**: two objects exchange a message or have a link only if their classes are associated (or one depends on the other).
- **States**: states of a state machine match the values of the status attribute / enum in the class diagram; events match operations or incoming messages.
- **Architecture**: components, packages and deployed artifacts name the same modules; every component appears on some node.
- **Names and language**: same spelling, same language (French or English), same casing conventions in every diagram.
- **Level of detail**: one level per diagram; domain-level diagrams do not mix with design-level details.

State any deliberate difference in the reply instead of leaving it as an unexplained inconsistency.
