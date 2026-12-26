# Why endpoint capabilities are needed

A patient walks into a doctor's office and hands the receptionist an insurance
card. When the doctor suggests a medication, the patient asks, **“How much
would I pay for that prescription?”**

The doctor checks through the office's electronic health record system.
Later, the patient checks through a mobile app. Both applications need an
estimate from the same insurance company for the same prescription.
**Which electronic address should each application use?**

## From the insurance card to the right service

The National Provider Directory (NPD) is designed to help software answer
three questions.

1. **Who is the payer, and which plan is this?** The plan name and identifiers
   on the card help the office match the patient's plan. A
   [Federated Payer Identifier (FPI)](https://github.com/ftrotter-gov/FederatedPayerIdentifier#identity-and-authority-model)
   gives the insurance company responsible for that plan a consistent
   identity across the different numbering systems it uses.
2. **Where can the office reach that payer electronically?** A payer can
   publish a [well-known file](https://github.com/ftrotter-gov/FederatedPayerIdentifier/blob/main/WellKnownFileFormat.md)
   listing its plans, the services it offers and the addresses where it offers
   them. Software connects to each service at an electronic address called
   an *endpoint*.
3. **Which address should the office use for this task?** The office needs
   the service that lets a provider check prescription benefits on a patient's
   behalf. The patient's app needs the service intended for members.

The NPD can bring that information together in a common format so software
can look up services across payers. The [NDH STU2 InsurancePlan profile](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/StructureDefinition-ndh-InsurancePlan.html)
describes how a plan links to its payer and its endpoints. Each
[Endpoint record](https://build.fhir.org/ig/HL7/fhir-us-ndh/en/StructureDefinition-ndh-Endpoint.html)
provides an address and a way to connect. This repository supplies the
vocabulary for finding a service by **task and caller role**.

## One plan, two ways to check a prescription

Consider [Aetna Medicare Dual Care, plan H8597-001](https://directory.cms.gov/fhir/InsurancePlan/ffb8b1aa-1959-49e4-af0d-3815e67ff0c3).
In the NPD, this plan links to [Aetna Better Health of Texas](https://directory.cms.gov/fhir/Organization/3f9af4c3-d735-5c9b-9674-33cdd1864d6b)
and 12 endpoints.

The [payer well-known file in the CMS seed data](https://github.com/ftrotter-gov/CMSPayerEndpointSeed/blob/main/payer_index_files/medicare_advantage/aetna_better_health_of_texas_inc/aetna_better_health_of_texas_inc_3f9af4c3-d735-5c9b-9674-33cdd1864d6b.well_known_payer.json#L131-L132)
labels two of those addresses for real-time pharmacy benefit checks.
The name before `#` identifies the service. The `1.0` after it tells each
application which version of the implementation guide (IG) the payer advertises.

| Who is asking? | Complete key from the payer file | Service address and NPD record |
| --- | --- | --- |
| Doctor on behalf of a patient | `carin_rtpbc_provider_endpoint#1.0` | `https://apix.cvshealth.com/realtimepharmacybenefitcheck/v1/` [Record](https://directory.cms.gov/fhir/Endpoint/1ca7eeea-7dd8-4be1-ab48-b99af9527a90) |
| Member checking their own benefits | `carin_rtpbc_member_endpoint#1.0` | `https://apif1.aetna.com/fhir/v1/realtimepharmacybenefitcheck/` [Record](https://directory.cms.gov/fhir/Endpoint/83cc7f32-70f9-401b-844d-9c79a2c4052b) |

Both directory records were named **FHIR API**. FHIR is a standard for
exchanging health information. The records preserved the addresses and
identified the communication standard, but omitted the advertised service
keys that distinguish the callers and identify the IG version.

Compare the proposed FHIR output for the [provider](capability/examples/provider.proposed.json)
and the [member](capability/examples/member.proposed.json). Each example adds
one advertisement to the corresponding CMS record.

## Why a list of endpoints leaves the question open

**One guide can cover several services.** An implementation guide
describes how to use a standard. Our [catalog](endpoint_types.json) associates
both pharmacy benefit codes with the same guide. Filtering by that guide
still leaves the doctor's software with both choices.

**A payer can organize its servers in different ways.** One payer might
offer patient access, provider access, prior authorization and both pharmacy
benefit services at one FHIR address. Another might use five addresses
operated by several vendors. A directory needs to represent both arrangements.
One address can advertise several capabilities, and several addresses can
advertise the same capability.

**Technical features alone can be ambiguous.** A FHIR [CapabilityStatement](https://hl7.org/fhir/R4/capabilitystatement.html)
can list the data a server handles, the operations it supports and the guides
it follows. It can also describe intended uses. Two servers could support the
same operations, yet one serves doctors and the other serves members.
In practice, software cannot count on every published CapabilityStatement
to identify the intended caller and task for each address in a consistent,
searchable way.

## What an endpoint capability adds

An **endpoint capability** is a service the publisher explicitly advertises
at an address. The [endpoint catalog](endpoint_types.json) gives that service
a shared name in the `type` field. The [proposed NPD extension](capability/README.md)
pairs the service name with its version when the publisher supplies one.
Software can look up the service alone or ask for an exact version.

Suppose the payer starts offering version 2.0 to members while the doctor's
office still uses version 1.0. A [single address](capability/examples/multiple-capabilities.synthetic.json)
could list member versions 1.0 and 2.0 alongside provider version 1.0.
Keeping each service and version together tells the office exactly which
version it can request.

Two plans that offer all three choices at that address can point to the
same directory record. Suppose a third plan uses that address for member
version 1.0 alone. It needs [a separate record at the same address](capability/README.md#sharing-an-address-across-plans).
Otherwise the doctor's office could find a provider service that the payer
never advertised for that plan.

The doctor's software can now ask the NPD a precise question.

> For plan H8597-001, where can a provider check prescription benefits using version 1.0?

The office could search for `carin_rtpbc_provider_endpoint#1.0` among the
plan's endpoints. The patient's app could search for
`carin_rtpbc_member_endpoint#1.0`. Each application can then consult its
selected server's CapabilityStatement for technical details.

The directory helps each caller find the right service. The payer's service
answers the patient's question about the cost of the prescription.
