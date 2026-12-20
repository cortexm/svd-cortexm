"""SVD of ARM Cortex-M core peripherals

Core peripherals (NVIC, SCB, SysTick, MPU, FPU, DWT, ITM, ...) of each core
(CM0 .. CM85) generated from CMSIS-Core headers (ARM CMSIS_6) and corrected
by own TOML patches. Vendor packages (svd-stm32) add them into SVD of chips
by core name from SVD <cpu> element.
"""
