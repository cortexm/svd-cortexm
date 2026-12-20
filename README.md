# svd-cortexm

SVD (System View Description) of ARM Cortex-M core peripherals: NVIC, SCB,
SysTick, MPU, FPU, DWT, ITM, TPI, CoreDebug, SAU, ... for cores CM0, CM0+,
CM1, CM3, CM4, CM7, CM23, CM33, CM35P, CM52, CM55, CM85.

## Source

ARM does not publish SVD of core peripherals (SVD files in
[Cortex_DFP](https://github.com/ARM-software/Cortex_DFP) are example devices
without peripherals). The machine readable source is CMSIS-Core:
`CMSIS/Core/Include/core_cm*.h` in
[CMSIS_6](https://github.com/ARM-software/CMSIS_6) (Apache-2.0):

- registers: offset, access (`__IM`, `__OM`, `__IOM`), short description
- fields: `<PERIPH>_<REG>_<FIELD>_Pos` and `_Msk`
- base addresses, optional parts by `__FPU_PRESENT`, `__MPU_PRESENT`, ...

Missing data (reset values, enumerated values, longer descriptions) are added
by own TOML patches (svd-patch) with reference to ARM Architecture Reference
Manuals (ARMv6-M, ARMv7-M, ARMv8-M) and Generic User Guides of cores.

## Planned

```
cmsis/<version>/core_cm*.h   original CMSIS-Core headers, never edited
patches/*.toml               own patches
tools/update.py              download of CMSIS-Core headers
```

Package contains SVD generated in build (converter is in svd-patch).

## License

MIT (Python code), Apache-2.0 (CMSIS-Core headers and data derived from them)
