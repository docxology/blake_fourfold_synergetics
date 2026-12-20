# Fourfold Vision interfaces

The package provides two installed commands and a Python API. The
[reproducibility guide](../reproducibility.md) gives the full staging,
hydration, and Template render sequence. Commands operate on a prepared
project checkout.

| Command | Inputs and outputs |
| --- | --- |
| `fourfold-figures` | Reads the argument graph and project figure inputs. Writes figures and their registry under `output/figures/`, visibility statistics under `output/data/`, and the viewer HTML and model JavaScript under `output/web/`. |
| `fourfold-validate` | Checks the local evidence ledgers, bibliography, geometry, figures, and visibility statistics. Checks upstream analysis when that artifact is present and writes `output/data/provenance_manifest.json`. Use the separate public release validator for export checks. |

The installed commands take their configuration from the checkout. They search
for a project ancestor containing both `data/argument_graph.yaml` and
`data/citation_ledger.yaml`, starting from the working directory and then
the installed module. Run them inside the checkout you intend to inspect.
The commands do not parse options, including `--help`. They exit
successfully when their work completes, and the validator reports collected
diagnostics with a nonzero exit. Filesystem and parsing errors may also
terminate a command. [Command implementation](../../src/fourfold_vision/cli.py)

Use the [Python reference](python.md) for imports, return values, and the
contracts between the manuscript pipeline components.
