import os
import shutil
import subprocess
import sys
import tarfile

import pytest

from src.utils.assets import scripts

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_fixnpcap_script_is_present_in_tree():
    assert os.path.isfile(scripts('fixnpcap.bat'))


def test_fixnpcap_script_is_included_in_sdist(tmp_path):
    """The "Fix npcap" button runs this script from the installed package.

    It used to be missing from MANIFEST.in, so it never shipped and the button
    only produced "The system cannot find the path specified."

    The sdist is built from a clean copy of the tree, because a stale
    aostats.egg-info/SOURCES.txt is reused by setuptools and would hide a
    missing MANIFEST.in entry.
    """
    pytest.importorskip('setuptools', reason='needed to build the sdist')

    source = str(tmp_path / 'source')
    shutil.copytree(
        REPO_ROOT, source,
        ignore=shutil.ignore_patterns(
            '.git', '.tox', '*.egg-info', '__pycache__',
            'build', 'dist', 'python_env'))

    dist = str(tmp_path / 'dist')
    subprocess.run(
        [sys.executable, 'setup.py', 'sdist', '--dist-dir', dist],
        cwd=source,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)

    archives = [f for f in os.listdir(dist) if f.endswith('.tar.gz')]
    assert archives, 'sdist was not built'

    with tarfile.open(os.path.join(dist, archives[0])) as archive:
        names = archive.getnames()

    assert any(name.endswith('src/scripts/fixnpcap.bat') for name in names), \
        'fixnpcap.bat is missing from the source distribution'
