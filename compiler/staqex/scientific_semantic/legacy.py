"""Historical import path for saved objects and existing callers."""

import sys as _sys
from . import assembly as _assembly

# Keep both import paths on the same patchable compiler bindings.
_sys.modules[__name__] = _assembly
