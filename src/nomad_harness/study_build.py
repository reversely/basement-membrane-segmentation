"""Reproducibly package the trusted numeric kernels for one sealed build.

The research modules include both pure functions and readers of private
ledgers. Export the exact definitions needed by the worker without their
storage, evaluation, reporting or scheduling code. This linker operates on
the checked-in kernel allowlist only. It never inspects or loads an agent's
Python in the parent interpreter.
"""
import ast
from functools import lru_cache
import hashlib
from pathlib import Path
import symtable

from .ledger import canonical, digest_bytes


HERE = Path(__file__).parent
# Every transitive definition exported to the role is named here. External
# imports required by these definitions are retained from their own module.
EXPORTS = {
    'encoder': {'CORE', 'CHANNELS', 'HALO', 'TILE', 'tile_origins', 'interpolate_points',
                'sample_features', 'predict_from_tokens'},
    'methods': {'Fitted', '_native', 'features_dim', 'fit', 'features', 'predict'},
    'metrics': {'calibrate'},
    'controls': {'half_roll', 'displaced_encoder'},
    'proposals': {'tensor_components'},
    'grid_features': {'TOKEN', 'OFFSETS', 'origins', 'project', 'predict'},
    'sampling': {'centers', 'overlap_weights', 'area_image'},
    'pitch_control': {'ARMS', 'TARGET_NM', 'resample', 'Grid', 'sample_features', 'scores'},
    'smoothing': {'smooth', 'SCALES'},
    'capacity_control': {'SEED', 'NATIVE', 'WIDTH', 'ROWS', 'Model', 'projection',
                         '_expand', 'fit', 'predict'},
}
WHOLE = ('directional_support', 'study_recipe', 'study_worker')


def globals_used(source):
    """Find global reads even in comprehensions, methods and nested classes."""
    dependencies = set()
    def visit(table):
        dependencies.update(s.get_name() for s in table.get_symbols() if s.is_global() and s.is_referenced())
        for child in table.get_children():
            visit(child)
    visit(symtable.symtable(source, '<kernel>', 'exec'))
    return dependencies


def extract(module, source):
    lines = source.splitlines(keepends=True)
    body, imports, exported = [], [], set()
    for node in ast.parse(source).body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(node)
            continue
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            names = {node.name}
        elif isinstance(node, ast.Assign):
            names = {x.id for t in node.targets for x in ast.walk(t) if isinstance(x, ast.Name)}
        else:
            continue
        if not names & EXPORTS[module]:
            continue
        if names - EXPORTS[module] or exported & names:
            raise ValueError(f'Ambiguous kernel exports from {module}')
        exported.update(names)
        first = min([node.lineno, *(x.lineno for x in getattr(node, 'decorator_list', ()))])
        body.append(''.join(lines[first-1:node.end_lineno]))
    if exported != EXPORTS[module]:
        raise ValueError(f'Unresolved numeric kernel in {module}')
    definitions = '\n'.join(body)
    required = globals_used(definitions)
    header = []
    for node in imports:
        names = [x for x in node.names if (x.asname or x.name) in required]
        if not names:
            continue
        if isinstance(node, ast.ImportFrom) and node.level:
            local = {node.module} if node.module else {name.name for name in names}
            if node.level != 1 or not local <= EXPORTS.keys():
                raise ValueError(f'Unapproved dependency in {module}')
        node.names = names
        header.append(ast.unparse(node))
    result = '\n'.join(header) + '\n\n' + definitions
    compile(result, module+'.py', 'exec')
    return result


@lru_cache(maxsize=1)
def _assemble(sources):
    return {f'policy/{module}.py': (extract(module, text) if module in EXPORTS else text)
            for module, text in sources}


def package(candidate=None):
    sources = tuple((name, (HERE/(name+'.py')).read_text(encoding='utf-8')) for name in (*EXPORTS, *WHOLE))
    bundle = _assemble(sources).copy()
    if candidate is not None:
        if set(candidate) != {'candidate.py', 'support.py'} or any(type(v) is not str for v in candidate.values()):
            raise ValueError('Only a sealed feature revision can extend the package')
        bundle.update(candidate)
    return bundle


def identity(bundle):
    return digest_bytes(canonical({name: hashlib.sha256(text.encode()).hexdigest()
                                   for name, text in bundle.items()}).encode())


def stage(root, bundle, expected):
    if identity(bundle) != expected:
        raise ValueError('Changed numeric build')
    allowed = {f'policy/{module}.py' for module in (*EXPORTS, *WHOLE)}
    if set(bundle) not in (allowed, allowed | {'candidate.py', 'support.py'}):
        raise ValueError('Changed numeric build paths')
    (root/'policy').mkdir(parents=True)
    for name, source in bundle.items():
        (root/name).write_text(source, encoding='utf-8', newline='\n')
