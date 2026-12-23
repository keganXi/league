import unittest

from game.match_engine.simulation import _EngineTransition, _run_engine_steps


class IterativeEngineLoopTests(unittest.TestCase):
    def test_transition_chain_runs_without_recursive_stack_growth(self):
        remaining = 5000
        calls = []

        def step(value):
            calls.append(value)
            if value < remaining:
                return _EngineTransition(value + 1)
            return value

        result = _run_engine_steps(step, 0)

        self.assertEqual(result, remaining)
        self.assertEqual(len(calls), remaining + 1)
        self.assertEqual(calls[-1], remaining)

    def test_final_result_is_returned_unchanged(self):
        expected = {"status": "completed"}

        def step():
            return expected

        self.assertIs(_run_engine_steps(step), expected)

    def test_transition_preserves_positional_and_keyword_arguments(self):
        def step(value, multiplier=1):
            if value == 2:
                return value * multiplier
            return _EngineTransition(value + 1, multiplier=multiplier)

        self.assertEqual(_run_engine_steps(step, 0, multiplier=4), 8)


if __name__ == "__main__":
    unittest.main()
