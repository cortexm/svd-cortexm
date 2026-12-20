# svd-cortexm

SVD (System View Description) of ARM Cortex-M core peripherals: NVIC, SCB,
SysTick, MPU, FPU, DWT, ITM, TPIU, DCB, SAU, PMU, ... for cores CM0, CM0+,
CM1, CM3, CM4, CM7, CM23, CM33, CM35P, CM52, CM55, CM85, SC000, SC300,
STAR-MC1, STAR-MC3.

## Installation

```
pip install svd-cortexm
```

## Usage

```python
import xml.etree.ElementTree as ET

import svd_cortexm

svd_cortexm.svd_names()             # ['CM0', 'CM0PLUS', 'CM1', ...]
svd_cortexm.svd_for_cpu('CM0+')     # 'CM0PLUS' (SVD <cpu> name)
svd_cortexm.svd_for_cpu('Cortex-M7')  # 'CM7' (pack core name)
svd_cortexm.sources()               # {'pack': 'ARM.CMSIS', 'version': '6.4.0'}
with svd_cortexm.open_svd('CM7') as svd_file:
    root = ET.parse(svd_file).getroot()
```

Each SVD has all optional parts of the core: FPU, MPU, caches, PMU, SAU
and non-secure aliases (`SCB_NS`, ...). Vendor SVD (svd-stm32) takes only
what its processor has (`<cpu>` flags `fpuPresent`, `mpuPresent`, ...).

## Source

ARM does not publish SVD of core peripherals (SVD files in
[Cortex_DFP](https://github.com/ARM-software/Cortex_DFP) are example devices
without peripherals). The machine readable source is CMSIS-Core:
`CMSIS/Core/Include/core_cm*.h` in
[CMSIS_6](https://github.com/ARM-software/CMSIS_6) (Apache-2.0), taken from
ARM.CMSIS pack on Keil pack server:

- registers: offset, size, access (`__IM`, `__OM`, `__IOM`), description
- fields: `<PERIPH>_<REG>_<FIELD>_Pos` and `_Msk`
- base addresses of instances

Headers are converted by `svd-patch cmsis` (svd-patch). Definitions which
can not be written into SVD are left out (`tools/build_svd.py -v` lists
them): fields grouping other fields (SCB CFSR `MEMFAULTSR`), aliases with
the same bits, masks which do not match their `_Pos` (errors in CMSIS,
fixed by patches).

Missing data (reset values, enumerated values, longer descriptions) will be
added by own patches with reference to ARM Architecture Reference Manuals
(ARMv6-M, ARMv7-M, ARMv8-M) and Generic User Guides of cores.

## Layout

```
cmsis/core_*.h               original CMSIS-Core headers, never edited
cmsis/LICENSE                Apache-2.0
svd_cortexm/sources.json     pack and version of headers
patches/*.toml               own patches (svd-patch format)
tools/update.py              download of CMSIS-Core headers
tools/build_svd.py           build of SVD files
tools/check_package.py       check of installed package
```

SVD files are not stored in git, they are built into package. Editable
install (`pip install -e .`) builds them into `svd_cortexm/`.

## Update headers

```
python3 tools/update.py --latest    # print latest version on pack server
# edit version in svd_cortexm/sources.json
python3 tools/update.py             # download headers into cmsis/
python3 tools/build_svd.py -v       # build SVD, list left out definitions
```

## Build

Build needs Python 3.13+ and svd-patch (build dependency, installed by
`python -m build` automatically).

```
python -m build
```

## Versions

Version is date of data snapshot `YYYY.M.D` (PEP 440, no leading zeros),
another release in same day is `YYYY.M.D.N`.

## Release

GitHub Actions build and check package on every push (`tests.yml`),
published release on GitHub is built, checked and uploaded to PyPI
(`publish.yml`, trusted publishing, environment `pypi`):

1. set version in `pyproject.toml`, commit, push
2. publish release on GitHub with tag `v{version}` (e.g. `v2026.12.20`)

Tag must match version in `pyproject.toml`, otherwise nothing is published.
Check of installed package: `python3 -I tools/check_package.py` (outside
of source tree).

## License

MIT (Python code), Apache-2.0 (CMSIS-Core headers and SVD files generated
from them, each SVD file keeps copyright notice of its header).
