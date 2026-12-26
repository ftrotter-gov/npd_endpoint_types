# NPD Endpoint Types

[Browse the endpoint types](endpoint_types.json) · [Download the raw JSON](https://raw.githubusercontent.com/ftrotter-gov/npd_endpoint_types/main/endpoint_types.json)

## About the Project

[Why endpoint capabilities are needed](WhyEndpointCapabiltiesAreNeeded.md) follows a patient from the doctor's office to a prescription benefit check and explains how software chooses the right endpoint.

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
object describes one service. A publisher can advertise several versions of
that service.

| Field | Meaning |
| --- | --- |
| `type` | Stable service code. Use it to look up the service across IG versions and profiles. |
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
the key identifies the service and can include an advertised protocol or IG
version and a profile. The value gives the payer's service URL. This excerpt
from the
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

Match the part before `#` to the catalog's `type`. Preserve the complete key
when publishing and resolving each address. For example,
`carin_bluebutton_endpoint#1.0` and `carin_bluebutton_endpoint#1.0_uscore3.1`
advertise the same service and IG version. The second specifies a profile.
They can point to different addresses.

The [FPI specification](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/FederatedPayerIdentifierSpecification.md#82-key-grammar)
defines how keys work at the index and plan group levels. It also describes
separate sandbox objects and developer links such as registration URLs.

## Advertising an endpoint capability

The [NPD Endpoint Capability proposal](capability/README.md) uses
[`endpoint_types.json`](endpoint_types.json) as the sole source of capability
codes. For example, the [member benefit check](capability/examples/member.proposed.json)
pairs `carin_rtpbc_member_endpoint` with the advertised `ig-version` of `1.0`
in one extension. The version is optional. The guide URL stays in the catalog.

Publish [several capabilities at one address](capability/examples/multiple-capabilities.synthetic.json)
by repeating the extension. Plans with the same set of advertised services,
versions and profiles at that address can share an Endpoint reference.
[Different sets](capability/README.md#sharing-an-address-across-plans) can
require distinct Endpoint records with the same URL.

The [two proposed searches](capability/README.md#searching-the-npd) let
clients find a service across versions (`endpoint-capability`) or match
one complete advertised key (`endpoint-capability-key:exact`).

### Provider-to-provider exchange

A provider can advertise general clinical exchange with other providers
over [FHIR, Direct or IHE](capability/README.md#provider-to-provider-exchange).
A [provider checking pharmacy benefits with a payer](capability/examples/provider.proposed.json)
uses a different service. See the [two Aetna Texas examples](capability/README.md#aetna-better-health-of-texas).

### Direct and IHE services

The catalog assigns NPD codes to tasks a client can select at an address.

- [Direct referrals](capability/examples/direct.synthetic.json) use
  `direct_referrals_endpoint`. The Direct entries draw on
  [NDH STU2 DirectTrust use cases](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/CodeSystem-NdhDirectTrustEndpointUsecaseCS.html).
  Mailbox behavior and routing instructions stay separate.
- [IHE patient discovery](capability/examples/ihe.synthetic.json) uses
  `ihe_xcpd_iti55_responding_gateway_sync_endpoint` for the synchronous
  responding gateway. The IHE entries distinguish the transaction, actor
  and exchange mode identified by the
  [NDH STU2 IHE connection value set](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/ValueSet-EndpointIheSpecificConnectionTypeVS.html).

The examples retain the native Direct and IHE codes in their NDH fields.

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
