import os
import tempfile

# runtime type checks (typeguard) are opt-in because they slow down import and execution; tests keep them on
os.environ.setdefault("DUMBO_ASP_TYPECHECK", "1")
# tests do not use (or fill) the cache of the user: core templates are built from the sources
os.environ.setdefault("DUMBO_ASP_CACHE_DIR", tempfile.mkdtemp(prefix="dumbo-asp-test-cache-"))
