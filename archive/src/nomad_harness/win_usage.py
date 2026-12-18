"""Windows sharing and atomic publication for the live attempt timing snapshots."""
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import io
import msvcrt
import os
from pathlib import WindowsPath
import threading

from .attempt_usage import Observation


GENERIC_READ = 0x80000000
FILE_SHARE_READ, FILE_SHARE_WRITE, FILE_SHARE_DELETE = 1, 2, 4
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x80
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
DELETE = 0x00010000
FILE_RENAME_INFO_EX = 22
FILE_RENAME_FLAG_REPLACE_IF_EXISTS = 1
FILE_RENAME_FLAG_POSIX_SEMANTICS = 2

_kernel = ctypes.WinDLL('kernel32', use_last_error=True)
_create = _kernel.CreateFileW
_create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                    wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
_create.restype = wintypes.HANDLE
_close = _kernel.CloseHandle
_close.argtypes = (wintypes.HANDLE,)
_close.restype = wintypes.BOOL
_set_info = _kernel.SetFileInformationByHandle
_set_info.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
_set_info.restype = wintypes.BOOL


class _RenameInfo(ctypes.Structure):
    _fields_ = [('flags', wintypes.DWORD), ('directory', wintypes.HANDLE),
                ('length', wintypes.DWORD), ('name', wintypes.WCHAR * 1)]


def _handle(path, access):
    sharing = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
    handle = _create(os.fspath(path), access, sharing, None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None)
    if handle == INVALID_HANDLE_VALUE:
        error = ctypes.WinError(ctypes.get_last_error())
        error.filename = str(path)
        raise error
    return handle


def _open_snapshot(path, flags):
    # Standard CRT read handles omit FILE_SHARE_DELETE, blocking the writer's
    # rename. An existing handle can keep reading its original complete file.
    handle = _handle(path, GENERIC_READ)
    try:
        # On success the file descriptor owns the handle and io.open closes it.
        return msvcrt.open_osfhandle(handle, flags)
    except BaseException:
        _close(handle)
        raise


class SharedUsagePath(WindowsPath):
    """Read-only pathname for the desk's timing reader and its usage descendants."""

    def open(self, mode='r', buffering=-1, encoding=None, errors=None, newline=None):
        if mode not in ('r', 'rt', 'rb'):
            raise ValueError('Usage snapshots are read-only in the desk')
        return io.open(os.fspath(self), mode, buffering, encoding, errors, newline, opener=_open_snapshot)


class PublishingUsagePath(WindowsPath):
    """Publish completed staging files without invalidating open readers of the old sample."""

    def replace(self, target):
        if (self.parent.name != 'usage' or self.suffix != '.pending'
                or target != self.with_suffix('.json')):
            raise ValueError('Only sibling timing snapshots can be published')
        # MoveFileExW still refuses an open destination even with DELETE sharing.
        # FileRenameInfoEx resolves relative names from the process directory.
        # Use the full destination and keep old handles valid through publication.
        name = str(target.absolute()).encode('utf-16-le')
        data = ctypes.create_string_buffer(ctypes.sizeof(_RenameInfo) + len(name))
        info = _RenameInfo.from_buffer(data)
        info.flags = FILE_RENAME_FLAG_REPLACE_IF_EXISTS | FILE_RENAME_FLAG_POSIX_SEMANTICS
        info.length = len(name)
        ctypes.memmove(ctypes.addressof(data) + _RenameInfo.name.offset, name, len(name))
        handle = _handle(self, DELETE)
        try:
            if not _set_info(handle, FILE_RENAME_INFO_EX, data, ctypes.sizeof(data)):
                error = ctypes.WinError(ctypes.get_last_error())
                error.filename, error.filename2 = str(self), str(target)
                raise error
        finally:
            _close(handle)
        return target


@contextmanager
def observe(root):
    """The pinned sampler retains its cadence, event identities and cost calculations."""
    stop = threading.Event()
    observer = Observation(PublishingUsagePath(root))
    thread = threading.Thread(target=observer.watch, args=(stop,), name='attempt-usage')
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
