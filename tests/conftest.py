import os

# runtime type checks (typeguard) are opt-in because they slow down import and execution; tests keep them on
os.environ.setdefault("DUMBO_ASP_TYPECHECK", "1")
