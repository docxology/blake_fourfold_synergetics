# API documentation maintenance

Use the [API index](README.md) to find the command and Python reference.
Check command names against [the package metadata](../../pyproject.toml) and
the supported package-level imports against
[`fourfold_vision.__all__`](../../src/fourfold_vision/__init__.py).

When documenting a writer or validator, verify input paths, produced files,
return values and exceptions against the implementation and native tests.
Keep public synthetic preview instructions within the documented
[release boundary](../rights.md).
