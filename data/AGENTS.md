# data/ — ledgers and manifests

The ledgers that carry every claim and its support: `claim_ledger.yaml`,
`citation_ledger.yaml`, `locator_ledger.yaml`, `source_ledger.yaml`, `argument_graph.yaml`,
`rights_matrix.yaml`, `public_release_allowlist.yaml`, `upstream_manifest.yaml` with its
metadata audits, the fourfold and analogy mappings, and the cover and fonds manifests.

## Rules

- **Every new claim gets an epistemic status and a ledger record.** Keep the warrants
  distinct: historical evidence, mathematical result, interpretive analogy, software output,
  and rights, which is a fifth explicit warrant class.
- **A reachable URL does not verify a claim.** `locator_ledger.yaml` records stable locators
  and retrieval status; retrieval is not verification, and metadata is not evidence about
  Blake or Fuller history.
- **Never publish the private Synergetics corpus or an unlicensed payload.** The public
  release allow-list decides what may leave; a manifest pinning a private source does not
  authorize publishing it.
- **A manifest named `synthetic` is synthetic.** `fuller_section_manifest.synthetic.yaml` may
  be cited as a synthetic construction, never as primary evidence.
- **`The Fuller Conjecture` is a reception source**, not Fuller primary evidence.
- Do not copy a complete upstream repository in; pin it here and read it from its authorised
  checkout.
