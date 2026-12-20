"""Check of installed package (run outside of source tree)

Usage:
    python3 -I tools/check_package.py
"""

import xml.etree.ElementTree as ET

import svd_cortexm

CORES = (
    'CM0', 'CM0PLUS', 'CM1', 'CM23', 'CM3', 'CM33', 'CM35P', 'CM4', 'CM52',
    'CM55', 'CM7', 'CM85', 'SC000', 'SC300', 'STARMC1', 'STARMC3')


def _peripheral(root, name):
    for peripheral in root.iter('peripheral'):
        if peripheral.findtext('name') == name:
            return peripheral
    raise AssertionError(f"no peripheral {name}")


def _register(peripheral, name):
    for register in peripheral.iter('register'):
        if register.findtext('name') == name:
            return register
    raise AssertionError(f"no register {name}")


def main():
    assert '/site-packages/' in svd_cortexm.__file__.replace('\\', '/'), (
        f"not installed package: {svd_cortexm.__file__}")
    source = svd_cortexm.sources()
    assert source['pack'] == 'ARM.CMSIS', source
    names = svd_cortexm.svd_names()
    assert names == sorted(CORES), names
    for name in names:
        with svd_cortexm.open_svd(name) as svd_file:
            root = ET.parse(svd_file).getroot()
        assert root.tag == 'device', name
        assert root.findtext('name') == name, name
        assert root.findtext('version') == source['version'], name
        for peripheral_name in ('SCB', 'NVIC', 'SysTick'):
            _peripheral(root, peripheral_name)
    print(f"{len(names)} SVD files OK")
    # core names from ST SVD <cpu> and from packs
    assert svd_cortexm.svd_for_cpu('CM0+') == 'CM0PLUS'
    assert svd_cortexm.svd_for_cpu('Cortex-M0+') == 'CM0PLUS'
    assert svd_cortexm.svd_for_cpu('Cortex-M33') == 'CM33'
    assert svd_cortexm.svd_for_cpu('cm7') == 'CM7'
    assert svd_cortexm.svd_for_cpu('Star-MC1') == 'STARMC1'
    assert svd_cortexm.svd_for_cpu('CA7') is None
    print("core names OK")
    with svd_cortexm.open_svd('CM7') as svd_file:
        root = ET.parse(svd_file).getroot()
    scb = _peripheral(root, 'SCB')
    assert scb.findtext('baseAddress') == '0xE000ED00'
    cpuid = _register(scb, 'CPUID')
    assert cpuid.findtext('access') == 'read-only'
    fields = {field.findtext('name') for field in cpuid.iter('field')}
    assert fields == {
        'IMPLEMENTER', 'VARIANT', 'ARCHITECTURE', 'PARTNO', 'REVISION'}, (
        fields)
    # field added by own patch (patches/cmsis_masks.toml)
    devtype = _register(_peripheral(root, 'TPIU'), 'DEVTYPE')
    assert 'SubType' in {
        field.findtext('name') for field in devtype.iter('field')}
    print("CM7 SCB and patched TPIU OK")


if __name__ == '__main__':
    main()
