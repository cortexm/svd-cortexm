"""Build SVD files of cores: CMSIS-Core headers + patches

Each CMSIS-Core header (cmsis/core_*.h, never edited) is converted to SVD
(svd-patch cmsis), with all optional parts present (FPU, MPU, caches, PMU,
SAU, non-secure aliases), then patched by all patch files
(patches/**/*.toml, sorted by name) and written into package
(svd_cortexm/<CORE>.svd, ignored by git).

Usage:
    python3 tools/build_svd.py [CORE ...]
        SVD files into svd_cortexm/ (for editable install)
    python3 tools/build_svd.py --output DIR
        SVD files into other directory (built package)

Build fails on conflicts and errors, stale entries (unmatched in all SVD
files the patch file applies to) are reported.
"""

import argparse
import glob
import json
import os
import sys

from svd_patch import apply as _apply
from svd_patch import cmsis as _cmsis
from svd_patch import patch as _patch
from svd_patch import svd as _svd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMSIS_DIR = 'cmsis'
PATCHES_DIR = 'patches'
PACKAGE_DIR = 'svd_cortexm'
SOURCES_FILE = os.path.join(PACKAGE_DIR, 'sources.json')
SVD_SUFFIX = '.svd'


def headers(root=ROOT_DIR, cores=None):
    """List of (core, path relative to root) of CMSIS-Core headers"""
    result = []
    for path in sorted(glob.glob(os.path.join(root, CMSIS_DIR, 'core_*.h'))):
        core = os.path.basename(path)[len('core_'):-len('.h')].upper()
        if cores and core not in cores:
            continue
        result.append((core, os.path.relpath(path, root)))
    return result


def patch_paths(root=ROOT_DIR):
    """Patch files relative to root, in order of applying"""
    return sorted(
        os.path.relpath(path, root) for path in glob.glob(
            os.path.join(root, PATCHES_DIR, '**', '*.toml'), recursive=True))


def _entry_id(entry):
    return f"{entry.source}: {entry.path}"


def build(output_dir, root=ROOT_DIR, cores=None, verbose=False):
    """Build SVD files of all (or given) cores

    Return:
        list of paths of built files

    Raise:
        RuntimeError on conflicts and errors
    """
    with open(os.path.join(root, SOURCES_FILE), encoding='utf-8') as file:
        source = json.load(file)
    cwd = os.getcwd()
    # patch files are loaded with paths relative to root (source in report)
    os.chdir(root)
    try:
        patch_files = [_patch.load(path) for path in patch_paths(root)]
        files = headers(root, cores)
    finally:
        os.chdir(cwd)
    if not files:
        raise RuntimeError(f"no headers in {CMSIS_DIR}/ (run tools/update.py)")
    os.makedirs(output_dir, exist_ok=True)
    totals = dict.fromkeys(_apply.STATUSES, 0)
    seen = set()
    matched = set()
    problems = []
    outputs = []
    for core, header in files:
        with open(os.path.join(root, header), encoding='utf-8') as file:
            text = file.read()
        notes = []
        document = _cmsis.convert(
            text, core, version=source['version'],
            source=(
                f"{os.path.basename(header)}"
                f" ({source['pack']} {source['version']})"),
            report=notes)
        report = _apply.apply(document, patch_files, core)
        out_path = os.path.join(output_dir, core + SVD_SUFFIX)
        _svd.save(document, out_path)
        outputs.append(out_path)
        for status, count in report.counts().items():
            totals[status] += count
        entries = [
            result for result in report.results if result.entry is not None]
        seen |= {_entry_id(result.entry) for result in entries}
        matched |= {
            _entry_id(result.entry) for result in entries
            if result.status != _apply.UNMATCHED}
        problems += [
            f"{core}: {result}" for result in report.results
            if result.status in (_apply.CONFLICT, _apply.ERROR)]
        if verbose:
            counts = ', '.join(
                f"{status} {count}"
                for status, count in report.counts().items() if count)
            print(
                f"  {core}: {len(document.peripherals())} peripherals,"
                f" {counts or 'no patches'}")
            for note in notes:
                print(f"    {note}")
    for entry in sorted(seen - matched):
        print(f"Warning: stale entry (matched in no SVD file): {entry}")
    print(
        f"{len(outputs)} SVD files ({source['pack']} {source['version']}),"
        f" {len(patch_files)} patch files"
        + ''.join(
            f", {status} {count}" for status, count in totals.items()
            if count and status != _apply.UNMATCHED))
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        raise RuntimeError(f"{len(problems)} conflicts or errors in patches")
    return outputs


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='\n'.join(__doc__.splitlines()[8:]))
    parser.add_argument('cores', nargs='*', help='cores to build (CM4)')
    parser.add_argument(
        '-o', '--output', default=os.path.join(ROOT_DIR, PACKAGE_DIR),
        help='output directory (default: svd_cortexm in source tree)')
    parser.add_argument(
        '-v', '--verbose', action='store_true',
        help='print result of each core and left out definitions')
    args = parser.parse_args()
    try:
        build(
            os.path.abspath(args.output),
            cores=[core.upper() for core in args.cores],
            verbose=args.verbose)
    except (
            RuntimeError, _patch.PatchError, _svd.SvdError,
            _cmsis.CmsisError) as err:
        sys.exit(f"Error: {err}")


if __name__ == '__main__':
    main()
