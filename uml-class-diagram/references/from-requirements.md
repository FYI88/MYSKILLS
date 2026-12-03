# From requirements to a class diagram

1. **Underline the nouns** in the requirements or use case text: candidate classes. Keep business concepts; drop UI words (page, button), synonyms and pure attributes (a date, a price).
2. **Find attributes**: nouns that describe a class and hold a simple value.
3. **Find relationships**: verbs between two classes ("a client places orders", "a book is written by authors"). Each verb phrase is an association name; add multiplicities by asking "how many on each side?" in both directions.
4. **Find generalizations**: "X is a kind of Y" with the same behaviour for the whole life of the object (Visitor / Client are kinds of Internaute only if they really share structure).
5. **Find operations** (design level only): verbs a class performs on its own data.
6. **Check**: every use case of the system can be served by these classes; no class without relationship; many-to-many with data becomes an association class.

## From an ER diagram / MCD
Entity -> class; attribute -> attribute; association -> association (drop foreign keys); N-N with attributes -> association class; weak entity -> composition.

## Domain model vs design model
Domain: business concepts only, key attributes, no getters/setters, no technical classes. Design: add types, visibility, operations, interfaces, controllers. Ask or state which one you produced.
