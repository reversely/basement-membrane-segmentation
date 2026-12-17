"""Use only the registered serial faces and an independently published release."""
from base64 import b64decode
import numpy as np
import pytest

from interplane import serial_evaluation as scoring, serial_inspector as view, serial_sources
from interplane.paths import locations
from nomad_harness.trial_control import PRIVATE, PUBLIC, read

NAME = 'serial-frozen-depth'
PROJECT = PUBLIC.parents[2]
REG = read(PUBLIC/NAME/'registration.json')
DESIGN = REG['design']
STACK = REG['inputs']
FACES = [p['name'] for p in STACK['planes']]


def test_serial_window_bounds_on_registered_native_dimensions():
    for plane in STACK['planes']:
        h,w = plane['shape']
        left,top,width,height,stride = view._window([h,w],None)
        assert (left,top,width,height)==(0,0,w,h)
        assert 0<max(h,w)/stride<=960
        for x,y in [(0,0),(w-1,h-1),(w//2,h//2)]:
            i,j,a,b,s = view._window([h,w],(x,y))
            assert 0<=i<=x<i+a<=w and 0<=j<=y<j+b<=h and s==1
        for invalid in [(w,h),(-1,0),(0,-1)]:
            with pytest.raises(ValueError):
                view._window([h,w],invalid)


def test_only_exact_published_arms_or_planes_are_available():
    if not (PUBLIC/NAME/'results.json').exists() or not (PRIVATE/NAME/'ledger.sqlite').exists():
        for face in FACES:
            with pytest.raises(PermissionError,match='published local result'):
                view.inspect_face(PROJECT,NAME,face,DESIGN['primary'])
        return
    with pytest.raises(PermissionError):
        view.inspect_face(PROJECT,NAME,DESIGN['held'],'prior')
    with pytest.raises(PermissionError):
        view.inspect_face(PROJECT,NAME,STACK['held']['path'],DESIGN['primary'])


@pytest.mark.parametrize('source',STACK['planes'],ids=FACES)
def test_view_reproduces_source_votes_and_preserves_unmarked_faces(source):
    root = locations()['microscopy']
    if (not (PUBLIC/NAME/'results.json').is_file() or not (PRIVATE/NAME/'ledger.sqlite').is_file()
            or not (root/'workspace.sqlite').exists()):
        pytest.skip('Requires released serial predictions and local acquisition data')
    face = source['name']
    marked = face==DESIGN['held']
    image = serial_sources.plane(root,source)
    for arm in DESIGN['arms'] if marked else [DESIGN['primary']]:
        record = view.inspect_face(PROJECT,NAME,face,arm)
        layers = {k:np.frombuffer(b64decode(a,validate=True),np.uint8).reshape(record['view'])
                  for k,a in record['layers'].items()}
        s = record['stride']
        assert np.array_equal(layers['image'],image[::s,::s])
        assert layers['votes'].max()<=len(record['folds'])
        assert record['pitch_nm']==source['pitch_nm']
        assert record['source']==source['array_sha256']
        assert record['coverage']['pixels']==image.size
        assert bool(record['focus'])==bool(record['coverage']['selected'])
        if record['focus']:
            x,y = record['focus']['x'],record['focus']['y']
            crop = view.inspect_face(PROJECT,NAME,face,arm,(x,y))
            a,b = crop['origin']
            votes = np.frombuffer(b64decode(crop['layers']['votes']),np.uint8).reshape(crop['view'])
            assert int(votes[y-b,x-a])*2>len(record['folds'])
        if not marked:
            assert record['metrics'] is None and set(layers)=={'image','votes'}
            assert not record['examples']
            continue
        actual = serial_sources.truth(root,STACK)
        prior = serial_sources.baseline(root,STACK)
        assert np.array_equal(layers['drawing'],actual[::s,::s])
        assert np.array_equal(layers['prior'],prior[::s,::s])
        assert scoring.scores(actual,prior)==record['metrics']['prior']
        for label,example in record['examples'].items():
            x,y = example['x'],example['y']
            assert actual[y,x] and prior[y,x]==(label=='lost')
            crop = view.inspect_face(PROJECT,NAME,face,arm,(x,y))
            a,b = crop['origin']
            votes = np.frombuffer(b64decode(crop['layers']['votes']),np.uint8).reshape(crop['view'])
            assert (int(votes[y-b,x-a])*2>len(record['folds']))==(label=='recovered')
            assert crop['stride']==1 and crop['seal']==record['seal']
