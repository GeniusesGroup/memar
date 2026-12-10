# Volume

## Abstract

A Volume is one stable logical identity bound to exactly one provider-issued Hardware region in one Hardware storage-space scope. One application may own multiple Volumes on one or many Hardware identifiers. A Volume is not an organization, address, Graph, or Record identity. A released [Volume_Identifier](./protocol/identifier.kh) is never reused while a stale reference could exist.

The base protocol is [Volume](./protocol/volume.kh). It is coordinate-profile-neutral. The first usable coordinate profile is [Volume_Byte_Addressable](./protocol/byte-addressable.kh); other coordinate profiles require an explicit provider capability and a separately composed contract. The byte-addressable view and the base region view identify the same Hardware, authority, stable space, backing incarnation, allocation incarnation, address kind, and exact bounds. The byte-addressable descriptor carries the geometry revision used to interpret those bounds. A consumer retains that captured descriptor through use; reopening by Volume identifier cannot refresh an earlier binding.

## Ownership boundaries

Hardware owns provider-issued region identity, coordinates, geometry, and fencing. Memory Volume owns the stable logical Volume identity and its binding. Base Volume does not allocate, release, resize, shrink, relocate, pool, or aggregate devices. Provisioning and release belong to the selected provider/composition; changing a region requires a new allocation incarnation and does not silently change a Volume binding.

A domain or application chooses placement among its Volumes and any replication, acknowledgement, cache-freshness, or near-data-compute policy. None is mandatory Volume semantics. This module does not claim that a provider realization currently exists.
