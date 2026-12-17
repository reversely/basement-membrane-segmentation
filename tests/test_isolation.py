import platform
import pytest

from nomad_harness.isolation import verify_boundary


@pytest.mark.skipif(platform.system() not in ('Darwin','Windows'), reason='Requires a supported OS boundary')
def test_numeric_process_cannot_read_write_or_connect_outside_grants():
    assert verify_boundary()['returncode'] == 0
