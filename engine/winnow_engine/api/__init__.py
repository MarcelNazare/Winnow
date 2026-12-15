# winnow_engine.api package.
#
# Do NOT eagerly re-export route modules here. `pipeline.orchestrator` imports
# `winnow_engine.api.ws_jobs` (for the broadcaster), which causes Python to
# execute this `__init__.py`. Eager imports here pull in every routes_*.py,
# including routes_render.py — which imports `pipeline.orchestrator` back
# while it is still loading. Result: circular import.
#
# `app.py` already imports the route modules explicitly, e.g.
#     from winnow_engine.api import routes_health, routes_probe, ...
# Python resolves those as submodule attributes without needing a
# re-export here.