# NPD Endpoint Types

[Browse the endpoint types](endpoint_types.json) · [Download the raw JSON](https://raw.githubusercontent.com/ftrotter-gov/npd_endpoint_types/main/endpoint_types.json)

## About the Project

An endpoint type names what a service does. A payer might publish one URL
for searching its provider directory and another for downloading the entire
directory. The two services have different type names, even when they use
the same implementation guide.

This repository maintains a shared list of endpoint types for the National
Provider Directory (NPD) project and the [Federated Payer Identifier (FPI) prototype](https://github.com/ftrotter-gov/FederatedPayerIdentifier).
The names start with the HL7 Da Vinci HRex
[Endpoint Name ValueSet](https://www.hl7.org/fhir/us/davinci-hrex/en/ValueSet-hrex-endpoint-name.html)
and also cover services from other guides and non-FHIR file formats.

## Reading the file

[`endpoint_types.json`](endpoint_types.json) is an array of objects. Each
object describes one endpoint family.

| Field | Meaning |
| --- | --- |
| `type` | Unique name for the family, without a version or profile suffix. Use this field for lookups. |
| `ig_url` | Link to the implementation guide or a project reference for a format without a guide. Several types can share a guide. |
| `documentation` | Description of what the service provides and who uses it. |

For example, search for `davinci_pdex_provider_directory_endpoint` to find
the query service. The corresponding download has its own entry in the file.

```json
{
  "type": "davinci_pdex_provider_directory_endpoint_all_at_once",
  "ig_url": "https://hl7.org/fhir/us/davinci-pdex-plan-net/",
  "documentation": "A bulk download URL for the payer's complete provider network directory delivered as a pre-generated NDJSON archive, intended for consumers who need the full dataset rather than incremental queries."
}
```

## Using a type in a payer index

In a [payer well-known index](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/WellKnownFileFormat.md),
the key identifies the endpoint family and can include a protocol version
and profile. The value gives the payer's service URL. This excerpt from the
[example index](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/example_wellknown_payer_index.json)
shows both directory services for one plan group.

```json
{
  "plan_endpoints": {
    "davinci_pdex_provider_directory_endpoint#1.1": "http://example.org/foo/bar/provider-directory",
    "davinci_pdex_provider_directory_endpoint_all_at_once#1.1": "http://example.org/foo/bar/provider-directory/all_at_once.ndjson.zip"
  }
}
```

To look up either key, take the part before `#` and match it to `type`.
Keep the full key when resolving the URL. For example, the two keys
`carin_bluebutton_endpoint#1.0` and `carin_bluebutton_endpoint#1.0_uscore3.1`
belong to the same family and can point to different services.

The [FPI specification](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/FederatedPayerIdentifierSpecification.md#82-key-grammar)
defines how keys work at the index and plan group levels. It also describes
separate sandbox objects and developer links such as registration URLs.

## Community

To propose a type or correct an entry, [open an issue](https://github.com/ftrotter-gov/npd_endpoint_types/issues)
or submit a pull request. Include the type name, a link to the relevant
guide or format, and a short description of the use case. See the
[contribution guide](CONTRIBUTING.md) for a local validation check and
[COMMUNITY.md](COMMUNITY.md) for project contacts.

## Policies

### Open Source Policy

We adhere to the [CMS Open Source Policy](https://github.com/CMSGov/cms-open-source-policy). Send questions to [opensource@cms.hhs.gov](mailto:opensource@cms.hhs.gov).

### Security and Responsible Disclosure Policy

Report vulnerabilities through [Bugcrowd](https://bugcrowd.com/cms-vdp).
Reports may be submitted anonymously. If you share contact information, we
will acknowledge receipt of your report within 3 business days. See
[SECURITY.md](SECURITY.md) for reporting guidance.

### Software Bill of Materials (SBOM)

The endpoint list is a static JSON file with no runtime dependencies. See the
[GitHub dependency graph](https://github.com/ftrotter-gov/npd_endpoint_types/network/dependencies)
for repository dependencies.

## Public domain

This project is in the public domain within the United States, and copyright and related rights in the work worldwide are waived through the [CC0 1.0 Universal public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/) as indicated in [LICENSE](LICENSE).

All contributions to this project will be released under the CC0 dedication. By submitting a pull request or issue, you are agreeing to comply with this waiver of copyright interest.
