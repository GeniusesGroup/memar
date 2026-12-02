# Service
A service is a non-inventory economic offering (seat, timing-interval, number, multiple-use). Pluggable for the same reason as [good](../good/good.md): the kernel's unit-general bookkeeping does not need it; organizations differ in where "service" ends and "good" begins. Invoice-line occupancy ([item-seat](edges/item-seat/item-seat.md)) is this capability realized at claim time, not Invoice kernel.

## Discussion

### Drawbacks

- "Service" is where most non-physical organizations live (booking, consulting, SaaS); keeping it pluggable means those orgs lean heavily on this module — but that is exactly what a pluggable module is for.

### Rationale and alternatives

- Invoice treats employee labor as a sold service (see [invoice](../../../modules/economics/invoice/invoice.md)) — evidence that "service" is a useful label, not a new primitive.
- Alternative rejected: a core service/good split — organizations disagree on the boundary (a bundled product+installation), so fixing it in core would force one taxonomy.

### Prior art

- Service-dominant logic in marketing treats goods as a special case of services; Memar stays neutral and lets both be specializations of product.

### Future possibilities

- A `schedulable` capability module unifying service seats, device channels, and estate spaces.
