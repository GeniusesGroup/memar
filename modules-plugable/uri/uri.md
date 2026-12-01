# URI

## Meaning
A URI is a standardized spelling that can identify or locate a resource. Its syntax is defined independently of the identity of any Memar subject and does not itself guarantee that the spelling resolves or that following it accesses the resource.

## Ownership
The generic URI contract is in [`modules-plugable/net/uri`](../net/uri/). URI protocols under this module family define particular spelling forms and their validation. When a URI spelling is used as an alternate name for a Memar subject, [`identifier-uri`](./identifier-uri/identifier-uri.md) associates it directly with that subject's `Identifier`. This association is optional and does not mint or replace identity.

URI presentation, such as a preview widget, is also pluggable. Subject modules depend on their own Identifier contracts; they do not acquire URI parsing, alias registration, or presentation responsibilities merely because their identity can have an alternate spelling.
