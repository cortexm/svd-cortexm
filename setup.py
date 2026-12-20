"""Build: SVD files of cores are built from CMSIS-Core headers and patches

CMSIS-Core headers (cmsis/) are converted to SVD and patched (patches/)
by tools/build_svd.py (svd-patch): built package gets SVD files, editable
install gets them in source tree (svd_cortexm/, ignored by git).

All metadata are in pyproject.toml
"""

import os
import sys

from setuptools import setup
from setuptools.command.build_py import build_py

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE = 'svd_cortexm'


def _build_svd():
    sys.path.insert(0, os.path.join(ROOT_DIR, 'tools'))
    import build_svd
    return build_svd


class BuildPySvd(build_py):
    """build_py which adds SVD files into package"""

    def run(self):
        super().run()
        build_svd = _build_svd()
        if self.editable_mode:
            # package data are used from source tree
            build_svd.build(os.path.join(ROOT_DIR, PACKAGE), ROOT_DIR)
            self._svd_outputs = []
        else:
            self._svd_outputs = build_svd.build(
                os.path.join(self.build_lib, PACKAGE), ROOT_DIR)

    def get_outputs(self, include_bytecode=True):
        return (
            super().get_outputs(include_bytecode)
            + getattr(self, '_svd_outputs', []))


setup(cmdclass={'build_py': BuildPySvd})
