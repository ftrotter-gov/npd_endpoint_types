"""Check the public NPD catalog, generated definitions and example advertisements."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
RESOURCES = ROOT / 'fsh-generated' / 'resources'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def example(name):
    return read(ROOT / 'examples' / (name + '.json'))


def resource(name):
    return read(RESOURCES / (name + '.json'))


DEFINITION = resource('StructureDefinition-npd-endpoint-capability')
URL = DEFINITION['url']
TERMS = resource('CodeSystem-npd-endpoint-capability')
SYSTEM = TERMS['url']
CODES = {c['code']: c for c in TERMS['concept']}
PROVIDER = 'carin_rtpbc_provider_endpoint'
MEMBER = 'carin_rtpbc_member_endpoint'


def advertised_key(ad):
    """Read one assertion by child URL, preserving version and profile text."""
    assert set(ad) == {'url', 'extension'} and ad['url'] == URL
    parts = {child['url']: child for child in ad['extension']}
    assert len(parts) == len(ad['extension']), 'Repeated child'
    assert 'capability' in parts and parts.keys() <= {'capability', 'ig-version', 'profile'}
    assert set(parts['capability']) == {'url', 'valueCoding'}
    coding = parts['capability']['valueCoding']
    code = coding['code']
    assert coding['system'] == SYSTEM and code in CODES, 'Unknown NPD capability'
    if 'display' in coding:
        assert coding['display'] == CODES[code]['display']
    assert 'profile' not in parts or 'ig-version' in parts
    for name, separator in [('ig-version', '#'), ('profile', '_')]:
        if name in parts:
            assert set(parts[name]) == {'url', 'valueString'}
            value = parts[name]['valueString']
            assert isinstance(value, str) and value and value.strip() == value
            assert '#' not in value and (name != 'ig-version' or '_' not in value)
            code += separator + value
    return code


def advertised(endpoint):
    keys = [advertised_key(e) for e in endpoint.get('extension', []) if e['url'] == URL]
    assert len(keys) == len(set(keys)), 'Duplicate capability, version and profile'
    return frozenset(keys)


def check_build():
    catalog = read(ROOT.parent / 'endpoint_types.json')
    assert catalog and all(set(row) == {'type', 'ig_url', 'documentation'} for row in catalog)
    assert all(isinstance(v, str) and v.strip() for row in catalog for v in row.values())
    assert len(catalog) == len(CODES) == len(TERMS['concept'])
    assert {row['type'] for row in catalog} == CODES.keys()
    for row in catalog:
        assert re.fullmatch(r'[a-z][a-z0-9_]*', row['type'])
        assert CODES[row['type']]['definition'] == row['documentation']
    vs = resource('ValueSet-npd-endpoint-capability')
    assert vs['compose'] == {'include': [{'system': SYSTEM}]}
    fields = {e['id']: e for e in DEFINITION['differential']['element']}
    assert fields['Extension.value[x]']['max'] == '0'
    assert fields['Extension.extension']['slicing']['rules'] == 'closed'
    slices = {e['sliceName'] for e in fields.values() if 'sliceName' in e}
    assert slices == {'capability', 'ig-version', 'profile'}
    for name in slices:
        path = 'Extension.extension:' + name
        child = fields[path]
        assert child['min'] == (1 if name == 'capability' else 0) and child['max'] == '1'
        assert fields[path + '.url']['fixedUri'] == name
        value = fields[path + '.value[x]']
        assert value['min'] == 1
        assert value['type'] == [{'code': 'Coding' if name == 'capability' else 'string'}]
    path = 'Extension.extension:capability.value[x]'
    assert fields[path]['binding'] == {'strength': 'required', 'valueSet': vs['url']}
    assert fields[path + '.system']['fixedUri'] == SYSTEM and fields[path + '.system']['min'] == 1
    assert fields[path + '.code']['min'] == 1
    service = resource('SearchParameter-npd-endpoint-capability-search')
    exact = resource('SearchParameter-npd-endpoint-capability-key')
    for param in [service, exact]:
        assert param['base'] == ['Endpoint']
        assert all(part in param['expression'] for part in (URL, SYSTEM, "url='capability'"))
    assert (service['code'], service['type']) == ('endpoint-capability', 'token')
    assert (exact['code'], exact['type']) == ('endpoint-capability-key', 'string')
    assert all(part in exact['expression'] for part in ('.select(', "url='ig-version'", "url='profile'"))


def check_keys():
    service = {'url': 'capability', 'valueCoding': {'system': SYSTEM, 'code': 'carin_bluebutton_endpoint'}}
    version = {'url': 'ig-version', 'valueString': '1.0'}
    profile = {'url': 'profile', 'valueString': 'uscore3.1'}

    def key(*parts):
        return advertised_key({'url': URL, 'extension': list(parts)})

    assert key(service) == 'carin_bluebutton_endpoint'
    assert key(profile, service, version) == 'carin_bluebutton_endpoint#1.0_uscore3.1'
    assert key(service, dict(version, valueString='1.10')) == 'carin_bluebutton_endpoint#1.10'
    other = {'url': 'capability', 'valueCoding': {'system': 'https://example.org/cs', 'code': MEMBER}}
    unknown = {'url': 'capability', 'valueCoding': {'system': SYSTEM, 'code': 'absent_from_catalog'}}
    for invalid in [[other], [unknown], [version], [service, profile], [service, version, version],
                    [service, dict(version, valueString=1.0)], [service, {'url': 'ig-uri'}]]:
        try:
            key(*invalid)
        except AssertionError:
            continue
        raise AssertionError(f'Accepted invalid advertisement {invalid}')


def check_provider_exchange():
    for protocol in ('fhir', 'direct', 'ihe'):
        code = protocol + '_provider_to_provider_endpoint'
        service = {'url': 'capability', 'valueCoding': {'system': SYSTEM, 'code': code}}
        ad = {'url': URL, 'extension': [service]}
        assert advertised_key(ad) == code
        if protocol == 'direct':
            inbox = example('direct.synthetic')
            inbox['extension'].append(ad)
            assert advertised(inbox) == {code, 'direct_referrals_endpoint'}


def check_examples():
    provider = example('provider.proposed')
    member = example('member.proposed')
    assert provider['id'] == '1ca7eeea-7dd8-4be1-ab48-b99af9527a90'
    assert provider['address'] == 'https://apix.cvshealth.com/realtimepharmacybenefitcheck/v1/'
    assert member['id'] == '83cc7f32-70f9-401b-844d-9c79a2c4052b'
    assert member['address'] == 'https://apif1.aetna.com/fhir/v1/realtimepharmacybenefitcheck/'
    assert advertised(provider) == {PROVIDER + '#1.0'}
    assert advertised(member) == {MEMBER + '#1.0'}
    shared = example('multiple-capabilities.synthetic')
    assert advertised(shared) == {PROVIDER + '#1.0', MEMBER + '#1.0', MEMBER + '#2.0'}
    assert PROVIDER + '#2.0' not in advertised(shared)
    direct = example('direct.synthetic')
    ihe = example('ihe.synthetic')
    assert advertised(direct) == {'direct_referrals_endpoint'}
    assert advertised(ihe) == {'ihe_xcpd_iti55_responding_gateway_sync_endpoint'}
    for endpoint in (provider, member, direct, ihe):
        native = [e for e in endpoint['extension'] if e['url'] != URL]
        assert native and not advertised(dict(endpoint, extension=native))


def check_plan_references():
    """At one URL, a plan sees only the advertisements on its own records."""
    shared = example('multiple-capabilities.synthetic')
    member_only = dict(shared, id='member-only', extension=[
        entry for entry in shared['extension']
        if entry['url'] == URL and advertised_key(entry) == MEMBER + '#1.0'
    ])
    records = {e['id']: e for e in (shared, member_only)}
    plans = {'A': [shared['id']], 'B': [shared['id']], 'C': [member_only['id']]}

    def keys_for(plan, address):
        return set().union(*(advertised(records[ref]) for ref in plans[plan]
                             if records[ref]['address'] == address))

    address = shared['address']
    assert keys_for('A', address) == keys_for('B', address) == advertised(shared)
    assert keys_for('C', address) == {MEMBER + '#1.0'}
    assert keys_for('C', address) != keys_for('A', address)


if __name__ == '__main__':
    check_build()
    check_keys()
    check_provider_exchange()
    check_examples()
    check_plan_references()
    print(f'Checked {len(CODES)} catalog codes, the extension, both search definitions, five examples and plan references.')
