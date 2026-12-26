// Draft NPD identifiers. build.py generates the CodeSystem from endpoint_types.json.
Alias: $NpdCapability = https://directory.cms.gov/fhir/CodeSystem/npd-endpoint-capability

ValueSet: NpdEndpointCapabilityVS
Id: npd-endpoint-capability
Title: "NPD Endpoint Capability Values"
Description: "Only service codes maintained in the NPD endpoint catalog."
* ^status = #draft
* ^experimental = true
* include codes from system $NpdCapability

Invariant: npd-profile-with-version
Description: "A profile qualifier requires an advertised version in the same capability."
Severity: #error
Expression: "extension.where(url='profile').exists() implies extension.where(url='ig-version').exists()"

Extension: NpdEndpointCapability
Id: npd-endpoint-capability
Title: "NPD Endpoint Capability"
Description: "A service advertised at this address. Repeat once for each distinct combination of NPD service code, optional advertised version and optional profile. Preserve qualifiers supplied by the publisher."
Context: Endpoint
* ^status = #draft
* ^experimental = true
* . 0..*
* . ^short = "One advertised capability at this endpoint"
* . obeys npd-profile-with-version
* value[x] 0..0
* extension contains
    capability 1..1 and
    ig-version 0..1 and
    profile 0..1
* extension ^slicing.rules = #closed
* extension[capability] ^short = "NPD service code from endpoint_types.json"
* extension[capability].value[x] 1..1
* extension[capability].value[x] only Coding
* extension[capability].valueCoding from NpdEndpointCapabilityVS (required)
* extension[capability].valueCoding.system 1..1
* extension[capability].valueCoding.system = $NpdCapability (exactly)
* extension[capability].valueCoding.code 1..1
* extension[ig-version] ^short = "Advertised IG or protocol version, preserved as text"
* extension[ig-version].value[x] 1..1
* extension[ig-version].value[x] only string
* extension[profile] ^short = "Optional profile qualifier, such as uscore3.1"
* extension[profile].value[x] 1..1
* extension[profile].value[x] only string

Instance: npd-endpoint-capability-search
InstanceOf: SearchParameter
Usage: #definition
* url = "https://directory.cms.gov/fhir/SearchParameter/npd-endpoint-capability-search"
* name = "NpdEndpointCapabilitySearch"
* status = #draft
* experimental = true
* description = "Find endpoints by NPD service code across all advertised versions and profiles."
* code = #endpoint-capability
* base[0] = #Endpoint
* type = #token
* expression = "Endpoint.extension.where(url='https://directory.cms.gov/fhir/StructureDefinition/npd-endpoint-capability').extension.where(url='capability').value.ofType(Coding).where(system='https://directory.cms.gov/fhir/CodeSystem/npd-endpoint-capability')"

Instance: npd-endpoint-capability-key
InstanceOf: SearchParameter
Usage: #definition
* url = "https://directory.cms.gov/fhir/SearchParameter/npd-endpoint-capability-key"
* name = "NpdEndpointCapabilityKey"
* status = #draft
* experimental = true
* description = "Match a complete key assembled within one capability occurrence. Use :exact and percent-encode # as %23."
* code = #endpoint-capability-key
* base[0] = #Endpoint
* type = #string
* expression = "Endpoint.extension.where(url='https://directory.cms.gov/fhir/StructureDefinition/npd-endpoint-capability').where(extension.where(url='capability').value.ofType(Coding).where(system='https://directory.cms.gov/fhir/CodeSystem/npd-endpoint-capability').exists()).select(extension.where(url='capability').value.ofType(Coding).code & ('#' + extension.where(url='ig-version').value.ofType(string)) & ('_' + extension.where(url='profile').value.ofType(string)))"
