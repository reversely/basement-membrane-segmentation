import platform
import pytest

from nomad_harness.isolation import verify_boundary


@pytest.mark.skipif(platform.system() != 'Darwin', reason='macOS seatbelt integration')
def test_numeric_process_cannot_read_write_or_connect_outside_grants():
    assert verify_boundary()['returncode'] == 0
