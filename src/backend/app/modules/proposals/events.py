"""Domain event handlers of `proposals` (modules.md, Section 6).

Subscribe with `app.shared.events.subscribe(EventType, handler)` inside `register_handlers()`.
"""


def register_handlers() -> None:
    """Called once by `app.main` at start-up."""
