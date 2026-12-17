"""Registered, unadapted recognition on a serial stack using the research trial ledger."""
from pathlib import Path
import json

import numpy as np

from nomad_harness import encoder, five_models, grid_features, head_models, methods, trial_control
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source
from . import serial, serial_evaluation as scoring, serial_sources, transfer_heads
from .paths import locations

KIND = 'serial-transfer'


def preparation(design):
    if (design['operator']!=KIND or design['limits']['max_fits']!=0
            or design['blocks']!=list(serial.BLOCKS) or design['grids']!=list(serial.GRIDS)
            or design['arms']!=[scoring.variant(b,g) for b in serial.BLOCKS for g in serial.GRIDS]
            or design['primary']!=scoring.variant(serial.BLOCKS[0], serial.GRIDS[1])):
        raise ValueError('This procedure only transfers the fixed heads and their own cutoffs')
    arms = {int(k):v for k,v in design['heads'].items()}
    frozen = transfer_heads.bind(design['source_trial'], arms)
    root = locations()['microscopy']
    stack = serial_sources.inventory(root, design['batch'])
    if (stack['baseline']['sha256'] != design['serial_baseline']['prediction']
            or stack['held']['array_sha256'] != design['serial_baseline']['drawing'].split('-')[0]
            or stack['held']['name'] != design['held'] or frozen.identity['release']!=design['origin']):
        raise ValueError('The live stack or source model differs from the registered evidence')
    return frozen, stack, root


def sources():
    files = [__file__, *(m.__file__ for m in (serial, serial_sources, scoring,
             transfer_heads, encoder, methods, grid_features, head_models, five_models))]
    return {Path(path).name:source(path) for path in files}


def register(design, frozen, stack):
    folder = PUBLIC/slug(design['proposal'])
    return dict(design=design, protocol=source(folder/'protocol.md'), controller=source(trial_control.__file__),
                sources=sources(), inputs=stack, models=frozen.identity)


def predict_plane(out, pixels, record, frozen, model, design):
    buffers = []
    def allocate(block, grid, name, shape, dtype):
        path = scoring.product(out, scoring.variant(block, grid), name)
        mapped = np.lib.format.open_memmap(path, mode='w+', shape=shape, dtype=dtype)
        buffers.append(mapped)
        return mapped

    def progress(done, total):
        if done==total or done%design['report_views']==0:
            print(f"  {record['name']}    {done}/{total} encoder views    both depths", flush=True)

    serial.predict(pixels, model, frozen.states, pitch=record['pitch_nm'], cutoffs=frozen.cutoffs,
                   stride=encoder.CORE//2, batch=design['view_batch'], allocate=allocate, progress=progress)
    for buffer in buffers:
        buffer.flush()
    buffers.clear()
    return scoring.audit_plane(out, record, design, frozen.identity)


def seal_predictions(active, stack, predictions):
    """Resolve one committed job per raw input and bind its entire product list."""
    rows = {r['fold']:r for r in active.ledger.rows('predict')}
    sealed, folders = {}, {}
    expected = {scoring.product('.', arm, field).name for arm in active.design['arms']
                for field in ('scores', 'decisions', 'fraction', 'mask')}
    for record in stack['planes']:
        name = record['name']
        row = rows[name]
        folder, summary = predictions[name, KIND]
        receipt = json.loads(row['receipt'])
        if (row['state']!='committed' or summary['name']!=name or summary['input']!=record['array_sha256']
                or set(summary['coverage'])!=set(active.design['arms'])
                or set(receipt['products'])!=expected or receipt['attempt']!=row['attempt']
                or receipt['result']!=summary):
            raise ValueError('Expected a committed set of native predictions for '+name)
        sealed[name] = dict(receipt=row['artifact_hash'], products=digest(receipt['products']),
                            input=record['array_sha256'])
        folders[name] = folder
    if set(rows)!=set(sealed):
        raise ValueError('Unexpected serial input')
    return sealed, folders


def pipeline(active, frozen, stack, root):
    design = active.design
    planes = {r['name']:r for r in stack['planes']}
    model = None

    def predict(name, method, out):
        nonlocal model
        if method!=KIND:
            raise ValueError('Unknown recognition operator')
        if model is None:
            model = encoder.load_encoder(frozen.encoder_path, frozen.encoder_digest)
        record = planes[name]
        return predict_plane(out, serial_sources.plane(root,record),record,frozen,model,design)

    predictions = active.stage('predict',[(k,KIND) for k in planes],predict)
    sealed, folders = seal_predictions(active, stack, predictions)
    if active.replay:
        for name, record in planes.items():
            if scoring.audit_plane(folders[name],record,design,frozen.identity)!=predictions[name,KIND][1]:
                raise ValueError('A native decision or coverage report failed replay')
    def evaluate(name, method, out):
        if name!=design['held'] or method!=KIND:
            raise ValueError('Invalid evaluation target')
        return scoring.evaluate(root, stack, design, sealed, folders)

    key = (design['held'],KIND)
    result = active.stage('evaluate',[key],evaluate)[key][1]
    if result['seal']!=digest(sealed) or active.replay and result!=evaluate(*key,None):
        raise ValueError('The independent assessment does not match the complete prediction set')
    return dict(result, predictions={n:predictions[n,KIND][1] for n in planes}, receipts=sealed)


def run(name, action):
    from .serial_design import authorized
    folder = PUBLIC/slug(name)
    design = read(folder/'design.json')
    cycle = PUBLIC.parent/'cycles'/slug(design['cycle'])
    if design['proposal']!=name or authorized(cycle)!=design:
        raise ValueError('Changed acquisition, source or admission')
    frozen, stack, root = preparation(design)
    registration = register(design, frozen, stack)
    return Trial(name, registration).perform(action, lambda active:pipeline(active, frozen, stack, root))
