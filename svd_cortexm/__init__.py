"""SVD of ARM Cortex-M core peripherals

Core peripherals (NVIC, SCB, SysTick, MPU, FPU, DWT, ITM, ...) of each core
(CM0 .. CM85) generated from CMSIS-Core headers (ARM CMSIS_6) and corrected
by own TOML patches. Each SVD has all optional parts of core (FPU, MPU,
caches, SAU, non-secure aliases _NS, ...), vendor SVD keeps only what its
processor has.

Vendor packages (svd-stm32) add them into SVD of chips by core name from
SVD <cpu> element or from pack ('CM0+', 'Cortex-M7'), see svd_for_cpu().
"""

import importlib.resources as _resources
import json as _json
import re as _re

SVD_SUFFIX = '.svd'


def sources():
    """CMSIS pack and its version of headers

    Return:
        dict: {'pack': 'ARM.CMSIS', 'version': '6.4.0'}
    """
    data = _resources.files(__name__).joinpath('sources.json').read_text()
    return _json.loads(data)


def svd_names():
    """Names of all available SVD files (cores)

    Return:
        sorted list of names ('CM0', 'CM0PLUS', 'CM4', 'STARMC1', ...)
    """
    return sorted(
        svd_file.name[:-len(SVD_SUFFIX)]
        for svd_file in _resources.files(__name__).iterdir()
        if svd_file.name.endswith(SVD_SUFFIX))


def svd_for_cpu(cpu):
    """SVD name for core name

    Arguments:
        cpu: core name from SVD <cpu> ('CM4', 'CM0+', 'CM0PLUS') or from
            pack ('Cortex-M4', 'Cortex-M0+', 'Star-MC1'), case insensitive

    Return:
        SVD name or None if core is unknown
    """
    name = _re.sub(r'^CORTEX-M', 'CM', cpu.strip().upper())
    name = name.replace('+', 'PLUS').replace('-', '')
    return name if name in svd_names() else None


def open_svd(name):
    """Open SVD file by name

    Arguments:
        name: SVD name (case insensitive), e.g. 'CM7'

    Return:
        binary file object with SVD (XML) content

    Raises:
        FileNotFoundError: SVD with this name is not in package
    """
    svd_file = _resources.files(__name__).joinpath(name.upper() + SVD_SUFFIX)
    if not svd_file.is_file():
        raise FileNotFoundError(f"SVD '{name}' not found in {__name__}")
    return svd_file.open('rb')
