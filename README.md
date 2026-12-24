# svd-cortexm

Archive of original CMSIS-Core headers from ARM, the machine readable
description of Cortex-M core peripherals (NVIC, SCB, SysTick, MPU, FPU, DWT,
ITM, TPIU, DCB, SAU, PMU, ...). Files are never edited.

It is an input for [cortexm-data](https://github.com/cortexm/cortexm-data),
which has a converter of these headers to SVD.

Cores: CM0, CM0+, CM1, CM3, CM4, CM7, CM23, CM33, CM35P, CM52, CM55, CM85,
SC000, SC300, STAR-MC1, STAR-MC3.

```
sources.json                 pack and version of headers
cmsis/core_*.h               original CMSIS-Core headers
cmsis/LICENSE                Apache-2.0
tools/update.py              download of headers
```

## Source

ARM does not publish SVD of core peripherals (SVD files in
[Cortex_DFP](https://github.com/ARM-software/Cortex_DFP) are example devices
without peripherals). Headers are `CMSIS/Core/Include/core_*.h` of
[CMSIS_6](https://github.com/ARM-software/CMSIS_6), taken from ARM.CMSIS pack
on Keil pack server.

## Update

```
python3 tools/update.py --latest    # print latest version on pack server
# edit version in sources.json
python3 tools/update.py             # download headers into cmsis/
```

## License

Headers: Apache-2.0 ([cmsis/LICENSE](cmsis/LICENSE)). Python code: MIT.
