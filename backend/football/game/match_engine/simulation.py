"""Iterative control-flow primitives for match simulation.

The action resolver can request its next state as a transition. The driver
executes those transitions in a loop, keeping the match flow off the Python
call stack while legacy action resolution is migrated in stages.
"""


class _EngineTransition:
    """A request to execute the next match-engine step with new arguments."""

    __slots__ = ("args", "kwargs")

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs


def _run_engine_steps(step, *args, **kwargs):
    """Execute state transitions iteratively until a final result is returned."""
    while True:
        result = step(*args, **kwargs)
        if not isinstance(result, _EngineTransition):
            return result
        args = result.args
        kwargs = result.kwargs
