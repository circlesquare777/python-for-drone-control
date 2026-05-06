"""
Quick verification that the development environment is set up
correctly for the rest of the book.

Run from the repository root:
    python -m chapter06_toolchain.verify_setup

Expected output: a checklist with all four items passing.
If anything fails, fix it before continuing to Chapter 7.
"""

import shutil
import subprocess
import sys


def check(name, ok, detail):
    mark = '✓' if ok else '✗'
    print(f'  {mark} {name}: {detail}')
    return ok


def main():
    print('Toolchain verification\n')
    all_ok = True

    # 1. Python version
    v = sys.version_info
    py_ok = v >= (3, 11)
    all_ok &= check(
        'Python version',
        py_ok,
        f'{v.major}.{v.minor}.{v.micro} '
        f'({"OK" if py_ok else "need 3.11+"})',
    )

    # 2. Virtual environment is active
    venv_ok = sys.prefix != sys.base_prefix
    all_ok &= check(
        'Virtual environment',
        venv_ok,
        f'prefix={sys.prefix}',
    )

    # 3. pip is functional
    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', '--version'],
            check=True, capture_output=True, timeout=5,
        )
        pip_ok = True
    except Exception:
        pip_ok = False
    all_ok &= check('pip', pip_ok, 'available' if pip_ok else 'missing')

    # 4. git
    git_ok = shutil.which('git') is not None
    all_ok &= check(
        'git',
        git_ok,
        'available' if git_ok else 'missing — install with apt/brew',
    )

    print()
    if all_ok:
        print('All checks passed. Continue to Chapter 7.')
    else:
        print('Some checks failed. Fix them before continuing.')
        sys.exit(1)


if __name__ == '__main__':
    main()
