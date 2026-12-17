"""Check published training evidence independently of the host's native wheels."""
from contextlib import contextmanager
import os
from pathlib import Path

import pytest


@pytest.fixture
def registered_tensor_runtime():
    """A registration can be audited everywhere. Execution requires the exact native build."""
    from nomad_harness import loss_validation, tensor_boundary, trial_control
    from nomad_harness.trial_control import PUBLIC, digest, read, source

    @contextmanager
    def check(registration):
        design = registration['design']
        folder = PUBLIC/design['proposal']
        assert read(folder/'design.json') == design
        assert registration['controller'] == source(trial_control.__file__)
        assert registration['protocol'] == source(folder/'protocol.md')
        for name, checksum in registration['sources'].items():
            assert source(Path(trial_control.__file__).with_name(name)) == checksum, name

        cycle = PUBLIC.parent/'cycles'/design['cycle']
        parent = design.get('implementation', design['source_trial'])
        implementation = cycle/'implementations'/parent
        validation = read(implementation/'validation.json')
        assert validation['passed'] and validation['revision'] == design['revision']
        assert validation['submission'] == digest(read(implementation/'submission.json'))
        assert validation['verifier'] == source(loss_validation.__file__)
        assert validation['worker'] == source(loss_validation.WORKER)
        original = read(PUBLIC/('loss-'+parent)/'design.json')
        assert original['validation'] == digest(validation)

        expected = validation['runtime']
        installed = tensor_boundary.identity()
        assert {k: v['version'] for k, v in installed.items()} == {
            k: v['version'] for k, v in expected.items()}
        if os.name == 'nt':
            # Report the affected distributions directly on a native replay failure.
            assert installed == expected, 'The registered Windows tensor manifest changed'
        if installed == expected:
            yield
        else:
            # These published submissions ran on Windows. A Linux wheel of the
            # same version has different native files and must be refused.
            assert installed['torch']['manifest'] != expected['torch']['manifest']
            with pytest.raises(ValueError, match='unchanged tensor runtime'):
                yield

    return check
