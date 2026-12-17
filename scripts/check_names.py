"""Catch missing global bindings even on branches that require sealed data."""
import builtins
from pathlib import Path
import symtable
import types

ROOT = Path(__file__).resolve().parents[1]


def unbound(text,filename):
    """Ask Python's own compiler about scopes, including inlined comprehensions.

    An identifier can be local to a surrounding closure, a module binding, a
    builtin or an interpreter-provided module attribute. Only references with
    no binding in any of those scopes fail this check. This does not attempt
    to decide the runtime order of assignments or branch reachability.
    """
    root = symtable.symtable(text,filename,'exec')
    defined = set(vars(builtins)) | set(vars(types.ModuleType(filename))) | {'__file__','__cached__'}
    for symbol in root.get_symbols():
        if symbol.is_assigned() or symbol.is_imported() or symbol.is_namespace():
            defined.add(symbol.get_name())
    def inspect(scope):
        for ref in scope.get_symbols():
            if ref.is_referenced() and ref.is_global() and ref.get_name() not in defined:
                yield (filename,scope.get_lineno(),scope.get_name(),ref.get_name())
        for child in scope.get_children():
            yield from inspect(child)
    yield from inspect(root)


def check():
    count = 0
    failures = []
    for folder in ('src','scripts','tests','microscopy'):
        for base,dirs,files in (ROOT/folder).walk():
            dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
            for file in sorted(files):
                if file.endswith('.py'):
                    path = base/file
                    failures.extend(unbound(path.read_text(encoding='utf-8-sig'),path.relative_to(ROOT).as_posix()))
                    count += 1
    for name,line,scope,missing in failures:
        print(f'{name}:{line} in {scope} references unbound global {missing!r}')
    if failures:
        raise SystemExit(1)
    print(f'Checked global bindings in {count} Python files.')


if __name__=='__main__':
    check()
