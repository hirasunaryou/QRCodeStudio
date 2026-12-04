from language import tr
import ctypes as ct
from ctypes import wintypes as w
from io import BytesIO
import time


def copy_image(image, owner):
    user = ct.WinDLL("user32", use_last_error=True)
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    kernel.GlobalAlloc.argtypes = (w.UINT, ct.c_size_t)
    kernel.GlobalAlloc.restype = w.HANDLE
    kernel.GlobalLock.argtypes = (w.HANDLE,)
    kernel.GlobalLock.restype = ct.c_void_p
    kernel.GlobalUnlock.argtypes = (w.HANDLE,)
    kernel.GlobalFree.argtypes = (w.HANDLE,)
    kernel.GlobalFree.restype = w.HANDLE
    user.OpenClipboard.argtypes = (w.HWND,)
    user.SetClipboardData.argtypes = (w.UINT, w.HANDLE)
    user.SetClipboardData.restype = w.HANDLE

    buffer = BytesIO()
    image.save(buffer, "BMP")
    dib = buffer.getvalue()[14:]
    handle = kernel.GlobalAlloc(2, len(dib))
    if not handle:
        raise ct.WinError(ct.get_last_error())
    try:
        ptr = kernel.GlobalLock(handle)
        if not ptr:
            raise ct.WinError(ct.get_last_error())
        try:
            ct.memmove(ptr, dib, len(dib))
        finally:
            kernel.GlobalUnlock(handle)
        for _ in range(10):
            if user.OpenClipboard(owner):
                break
            time.sleep(0.02)
        else:
            raise OSError(tr("クリップボードを使用中です。少し待って再度お試しください。"))
        try:
            if not user.EmptyClipboard() or not user.SetClipboardData(8, handle):
                raise ct.WinError(ct.get_last_error())
            handle = None  # Windows now owns the CF_DIB memory.
        finally:
            user.CloseClipboard()
    finally:
        if handle:
            kernel.GlobalFree(handle)
