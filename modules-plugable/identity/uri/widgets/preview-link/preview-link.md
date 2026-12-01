# Preview link

## Meaning
A preview link is an optional presentation of a URI associated with an `Identifier`. For a web URI, the widget renders a compact HTML/CSS affordance for opening or recognizing the referenced subject. The URI-to-Identifier association is resolved by `IdentifierURIStorage`; presentation is a widget responsibility and does not change the subject's identity.

## Placement
The preview widget belongs in a pluggable URI module because it composes URI resolution with presentation. A kernel identity or URI protocol does not render or aggregate that experience.
