# The 14 UML diagram types

## Structure diagrams (what the system is made of)
| Diagram | Shows | Key elements | In PlantUML |
|---|---|---|---|
| Class | static structure | classes, attributes, operations, associations, inheritance | native |
| Object | a snapshot of instances | objects with values, links | native |
| Component | modular software architecture | components, provided/required interfaces, ports | native |
| Composite structure | internal structure of one element | parts, ports, connectors | approximated with nested components |
| Deployment | physical architecture | nodes, artifacts, communication paths | native |
| Package | organisation into packages / layers | packages, dependencies (import, access, merge) | native |
| Profile | UML extension for a domain | stereotypes, metaclasses, tagged values | approximated with a class diagram |

## Behaviour diagrams (what the system does)
| Diagram | Shows | Key elements | In PlantUML |
|---|---|---|---|
| Use case | functional scope from the users' view | actors, use cases, include/extend | native (the skill also has its own renderer) |
| Activity | flow of actions | actions, decisions, fork/join, swimlanes | native |
| State machine | life cycle of one object | states, transitions, event [guard] / action | native |

## Interaction diagrams (how parts talk)
| Diagram | Shows | Key elements | In PlantUML |
|---|---|---|---|
| Sequence | messages over time for one scenario | lifelines, messages, fragments (alt, opt, loop) | native |
| Communication | same interaction, structure first | objects, links, numbered messages | approximated with an object diagram |
| Interaction overview | how interactions chain together | activity flow whose nodes are interactions (ref) | approximated with an activity diagram |
| Timing | state changes on an explicit time axis | lifelines, states, durations, constraints | native |

## Which are usually enough?
Information system or web app report: use case, class, sequence (+ activity), state machine, component, deployment.
Embedded / real-time: add timing and state machines.
Architecture documentation: component, package, deployment (+ composite structure for detail).
