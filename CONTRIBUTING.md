# How to contribute

## Getting started

Check [endpoint_types.json](endpoint_types.json) for an existing service code.
When a payer advertises a new IG version of that service, reuse its code and
record the version in a separate [capability entry](capability/README.md).
See the [payer index example](README.md#using-a-type-in-a-payer-index).

Add new service codes, including Direct and IHE services, to the catalog
first. The build generates the NPD FHIR CodeSystem from this file. Maintain
the reference link in `ig_url` and keep the code stable across IG releases.

### Writing issues

[Open an issue](https://github.com/ftrotter-gov/npd_endpoint_types/issues)
with the proposed type, a link to the guide or format, and an example of the
service. If two services share a guide, explain how a client would choose
between them.

### Workflow and branching

Create a branch from `main`, edit the JSON file, and open a pull request.
If a name changes, list any callers or examples that need updating.

### Building the project

You can use the JSON file directly without building dependencies or running
a setup script.

### Coding style and linters

Use two spaces for indentation. Keep each `type` unique, use lowercase words
separated by underscores, and omit version suffixes in the catalog. Keep the
advertised version and profile in endpoint examples whenever supplied.
Write the description for someone deciding which service to call.

### Testing conventions

Run this check with Python 3 from the repository root. It checks the fields,
nonempty strings, and unique type names.

```sh
python3 - <<'PY'
import json
from pathlib import Path

rows = json.loads(Path("endpoint_types.json").read_text(encoding="utf-8"))
assert isinstance(rows, list) and rows
for row in rows:
    assert set(row) == {"type", "ig_url", "documentation"}, row
    assert all(isinstance(value, str) and value.strip() for value in row.values()), row
assert len({row["type"] for row in rows}) == len(rows), "Duplicate endpoint type"
PY
```

After changing the catalog or FHIR Shorthand, regenerate the draft resources
with SUSHI and check them against the examples.

```sh
python3 capability/build.py
python3 capability/check_examples.py
```

Include the regenerated resources with the source changes. The second command
can run on its own with Python 3. It checks the catalog, the extension, both
search definitions and the mapping between advertisements and complete payer
keys. Open each changed reference URL and confirm that it describes the service.

## Documentation

Update the [README](README.md) if a change affects how clients look up a type.
[COMMUNITY.md](COMMUNITY.md) lists the project contact.

## Policies

See the [Open Source Policy](README.md#open-source-policy),
[Security and Responsible Disclosure Policy](SECURITY.md), and
[public domain dedication](README.md#public-domain).
