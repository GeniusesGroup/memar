# Staff
Staff relates users to organizations as personnel (HR operations: attendance, shifts, leave, evaluation, referral).

## Boundary with Agency (`modules/rights/agency`)
An employee's authority to act on behalf of an organization is an instance of organizational Agency ([Agency](../../rights/agency/agency.md)), expressed through `agent_for` and its authorizing `Rule_Identifier` rather than duplicated as a separate rights primitive here. Operational HR concerns stay in `modules/management/staff`.

## Idea backlog from `_import` service comments
Review discipline per `vocabulary-discipline.handoff.md`. Nothing below is ratified. Edge-comment entries live in the per-edge docs.

### Person-position status
- **Idea**: change a position status sets it as finished position.

### Person-position listing
- **Idea**: listing person-positions must use Offset && Limit.
