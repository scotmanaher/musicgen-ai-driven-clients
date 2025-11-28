"""
Lightweight stub of the PyAV `av` module so AudioCraft/torchvision can import.

This project only uses MusicGen generation (audio), not video I/O.
If you ever need real video/container support, install PyAV and remove this stub:

    pip install av
"""

# ---- Minimal logging API used by torchvision.io.video ----

class _Logging:
    # PyAV exposes constants like av.logging.ERROR; we just fake them.
    ERROR = 40
    WARNING = 30
    INFO = 20
    DEBUG = 10

    @staticmethod
    def set_level(level):
        # No-op: we don't actually manage FFmpeg logging.
        return

# This is what torchvision expects: av.logging
logging = _Logging()


# ---- Minimal av.open stub ----

def open(*args, **kwargs):
    """Stub for av.open(...). Always fails with a clear message."""
    raise ImportError(
        "The 'av' module (PyAV) is not installed. "
        "Install it with 'pip install av' if you need to read/write video "
        "containers via av.open()."
    )


# ---- Fallback for any other unexpected attribute access ----

def __getattr__(name):
    raise ImportError(
        f"The 'av' module is stubbed in this project and does not "
        f"provide attribute '{name}'. Install the real 'av' package "
        f"if you need full video/container functionality."
    )