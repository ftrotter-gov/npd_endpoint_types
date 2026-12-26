# NPD Endpoint Capability

An endpoint capability describes a service the publisher advertises at an
address. One address can offer many services. One service can also be
available at several addresses.

## How to publish an advertisement

Add one [`npd-endpoint-capability` extension](fsh-generated/resources/StructureDefinition-npd-endpoint-capability.json)
to `Endpoint.extension` for each distinct service, version and profile
combination. The [NDH STU2 Endpoint profile](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/StructureDefinition-ndh-Endpoint.html)
allows additional extensions by URL.

Here is the advertisement for `carin_rtpbc_member_endpoint#1.0`.

```json
{
  "url": "https://directory.cms.gov/fhir/StructureDefinition/npd-endpoint-capability",
  "extension": [
    {
      "url": "capability",
      "valueCoding": {
        "system": "https://directory.cms.gov/fhir/CodeSystem/npd-endpoint-capability",
        "code": "carin_rtpbc_member_endpoint",
        "display": "CARIN Real-Time Pharmacy Benefit Check — Member"
      }
    },
    {
      "url": "ig-version",
      "valueString": "1.0"
    }
  ]
}
```

Each occurrence groups its own children. Read them by their local `url`,
in any order.

| Child | Occurrences | FHIR value | Meaning |
| --- | --- | --- | --- |
| `capability` | 1..1 | `valueCoding` | NPD code system and an exact `type` from [endpoint_types.json](../endpoint_types.json) |
| `ig-version` | 0..1 | `valueString` | Advertised implementation guide or protocol version, preserved as text |
| `profile` | 0..1 | `valueString` | Profile qualifier, such as `uscore3.1`, when a version is present |

Only the [NPD code system](fsh-generated/resources/CodeSystem-npd-endpoint-capability.json)
is in the [required value set](fsh-generated/resources/ValueSet-npd-endpoint-capability.json).
Look up the guide or reference URL in the catalog. No guide URL is needed
in the extension. If a publisher supplies an unknown service code, resolve
it with the publisher or add the service to the catalog before advertising
it in NPD. A shared address alone cannot establish which service was intended.

Preserve any version supplied by the publisher, including trailing zeros.
If the publisher supplies no version, omit `ig-version`. A missing version
leaves the version unspecified, even when only one version is known.
To reconstruct the [payer key](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/FederatedPayerIdentifierSpecification.md#82-key-grammar),
start with the code, append `#` and the version when present, then append
`_` and the profile when present. For example,
`carin_bluebutton_endpoint#1.0_uscore3.1` preserves both qualifiers.

## Aetna Better Health of Texas

[Aetna Medicare Dual Care, plan H8597-001](https://directory.cms.gov/fhir/InsurancePlan/ffb8b1aa-1959-49e4-af0d-3815e67ff0c3)
references two addresses for real-time pharmacy benefit checks. A clinician
uses the provider address to check benefits for a patient. A member uses
the other address to check their own benefits.

The [CMS payer seed file](https://github.com/ftrotter-gov/CMSPayerEndpointSeed/blob/main/payer_index_files/medicare_advantage/aetna_better_health_of_texas_inc/aetna_better_health_of_texas_inc_3f9af4c3-d735-5c9b-9674-33cdd1864d6b.well_known_payer.json#L131-L132)
provides the advertised keys. Each proposed FHIR R4 Endpoint below keeps the
CMS record's ID, address and existing fields and adds one
`npd-endpoint-capability` extension. Both records preserve the publisher's
`1.0` as the `ig-version` string.

| Proposed FHIR output and source | Complete advertised key | Address |
| --- | --- | --- |
| [Member Endpoint JSON](examples/member.proposed.json) · [CMS record](https://directory.cms.gov/fhir/Endpoint/83cc7f32-70f9-401b-844d-9c79a2c4052b) | `carin_rtpbc_member_endpoint#1.0` | `https://apif1.aetna.com/fhir/v1/realtimepharmacybenefitcheck/` |
| [Provider Endpoint JSON](examples/provider.proposed.json) · [CMS record](https://directory.cms.gov/fhir/Endpoint/1ca7eeea-7dd8-4be1-ab48-b99af9527a90) | `carin_rtpbc_provider_endpoint#1.0` | `https://apix.cvshealth.com/realtimepharmacybenefitcheck/v1/` |

## Sharing an address across plans

A single service with one advertised version at a URL needs just one
occurrence. Publishers are encouraged to offer multiple services at one
address. Advertise them together on one Endpoint wherever they apply to
the same plans and share the same connection details.

The [shared URL example](examples/multiple-capabilities.synthetic.json)
advertises provider version 1.0 and member versions 1.0 and 2.0. Suppose
three plans use that URL in production.

| Plan | Services advertised at `https://example.org/fhir/benefits` | Endpoint reference |
| --- | --- | --- |
| A | Provider 1.0, Member 1.0, Member 2.0 | `Endpoint/fictional-shared-service` |
| B | Member 2.0, Provider 1.0, Member 1.0 | `Endpoint/fictional-shared-service` |
| C | Member 1.0 | `Endpoint/member-only` |

First apply the [payer index and plan group rules](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/FederatedPayerIdentifierSpecification.md#86-endpoint-resolution)
for each key and environment. A plan group can inherit a default address,
override it with a URL or suppress it with `null`. Compare each plan's
**set of complete keys** at the address after resolving those choices.
Order and display text do not affect the set.

Plans A and B can reference the same Endpoint because the sets match.
Plan C needs a different Endpoint object at the same URL. Reusing the first
record for C would advertise two additional services or versions for that
plan. A difference in a single version or profile can also require a separate
record. Keep production and sandbox separate.

NPD determines which objects to share. For each plan and address, the
union of the keys on all referenced Endpoint records at that address
must equal the set advertised for that plan. An absent key means the
publisher made no assertion for that plan.

A client looking up a plan should
select only the [Endpoint references on that InsurancePlan](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/StructureDefinition-ndh-InsurancePlan.html).
Compare resource references when filtering search results. Matching URLs
alone can include services from another plan.

## Provider-to-provider exchange

Use one of the following NPD codes when the publisher advertises general
clinical exchange between providers. A client can search for the code
even when it has no specific workflow in mind.

| Protocol | NPD capability | Example use |
| --- | --- | --- |
| FHIR | `fhir_provider_to_provider_endpoint` | A clinic locates another provider's FHIR service for clinical exchange. |
| Direct | `direct_provider_to_provider_endpoint` | A clinician finds the receiving provider's general clinical inbox. |
| IHE | `ihe_provider_to_provider_endpoint` | A practice locates another provider's IHE service and checks which transactions it offers. |

For Direct, the [NDH STU2 provider exchange use case](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/CodeSystem-NdhDirectTrustEndpointUsecaseCS.html#NdhDirectTrustEndpointUsecaseCS-provider-provider-data-exchange)
can also appear in `ig-usecase`. Keep the
[standard FHIR use cases](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/CodeSystem-NdhFhirEndpointUseCaseCS.html)
and [IHE connection details](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/ValueSet-EndpointIheSpecificConnectionTypeVS.html)
in their respective NDH fields. The NPD codes identify the intended parties.

For example, an address advertised for both general Direct messages and
referrals gets two occurrences, one for `direct_provider_to_provider_endpoint`
and one for `direct_referrals_endpoint`. A referral listing alone makes no
claim about general messaging. The Aetna provider example above concerns
a provider contacting a payer, so it carries only the pharmacy benefit code.

## Direct and IHE

The [Direct example](examples/direct.synthetic.json) advertises
`direct_referrals_endpoint`. Its standard [DirectTrust use case](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/CodeSystem-NdhDirectTrustEndpointUsecaseCS.html#NdhDirectTrustEndpointUsecaseCS-referrals)
remains in `ig-usecase`. The [IHE example](examples/ihe.synthetic.json)
advertises `ihe_xcpd_iti55_responding_gateway_sync_endpoint` for synchronous
patient discovery. Its [IHE transaction code](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/ValueSet-EndpointIheSpecificConnectionTypeVS.html)
remains in the standard IHE connection extension. Neither example supplies
an IG version.

## Searching the NPD

The proposed NPD API requires both searches. The identifiers and queries
here are drafts.

### Find a service across all versions

The [service search](fsh-generated/resources/SearchParameter-npd-endpoint-capability-search.json)
matches the NPD code, including advertisements with no version. For the
member service, either member version in the shared example qualifies.

```http
GET /fhir/Endpoint?endpoint-capability=carin_rtpbc_member_endpoint
```

### Find an exact advertised key

The [exact key search](fsh-generated/resources/SearchParameter-npd-endpoint-capability-key.json)
constructs each key within **one** occurrence of the extension. Use `:exact`
and encode `#` as `%23` in a URL.

```http
GET /fhir/Endpoint?endpoint-capability-key:exact=carin_rtpbc_member_endpoint%231.0
```

This matches member version 1.0 with no profile qualifier. An exact key
without a version matches only an unversioned advertisement. Include the
profile suffix to select an exact profile.

```http
GET /fhir/Endpoint?endpoint-capability-key:exact=carin_bluebutton_endpoint%231.0_uscore3.1
```

The shared example must **never** match
`carin_rtpbc_provider_endpoint#2.0`. Only the member service advertises
version 2.0.

## Building and checking the draft

From the repository root, run the following commands with Python 3 and SUSHI.

```sh
python3 capability/build.py
python3 capability/check_examples.py
```

The [build script](build.py) generates the code system from the catalog
and compiles the [FHIR Shorthand](input/fsh/npd-endpoint-capability.fsh).
Run the checks alone to verify the published files without SUSHI.
