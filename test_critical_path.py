import unittest

from critical_path import critical_path
from brute_force import brute_force_critical_path


class TestCriticalPath(unittest.TestCase):

    def check_both_algorithms(self, graph, duration, expected_duration, expected_paths):
        fast = critical_path(graph, duration)
        slow = brute_force_critical_path(graph, duration)

        self.assertEqual(fast["project_duration"], expected_duration)
        self.assertEqual(slow["project_duration"], expected_duration)

        # Compare paths without depending on their display order.
        fast_paths = {tuple(path) for path in fast["critical_paths"]}
        slow_paths = {tuple(path) for path in slow["critical_paths"]}
        expected = {tuple(path) for path in expected_paths}

        self.assertEqual(fast_paths, expected)
        self.assertEqual(slow_paths, expected)

    def test_given_example(self):
        graph = {
            "A": ["B", "C"], "B": ["D"], "C": ["E", "F"],
            "D": ["E"], "E": [], "F": []
        }
        duration = {"A": 3, "B": 2, "C": 4, "D": 5, "E": 2, "F": 3}
        self.check_both_algorithms(graph, duration, 12, [["A", "B", "D", "E"]])

    def test_independent_activities(self):
        graph = {"A": [], "B": [], "C": []}
        duration = {"A": 2, "B": 5, "C": 3}
        self.check_both_algorithms(graph, duration, 5, [["B"]])

    def test_single_chain(self):
        graph = {"A": ["B"], "B": ["C"], "C": []}
        duration = {"A": 2, "B": 3, "C": 4}
        self.check_both_algorithms(graph, duration, 9, [["A", "B", "C"]])

    def test_two_equal_critical_paths(self):
        graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
        duration = {"A": 1, "B": 3, "C": 3, "D": 2}
        self.check_both_algorithms(
            graph, duration, 6,
            [["A", "B", "D"], ["A", "C", "D"]]
        )

    def test_cycle_is_rejected(self):
        graph = {"A": ["B"], "B": ["C"], "C": ["A"]}
        duration = {"A": 1, "B": 1, "C": 1}
        with self.assertRaises(ValueError):
            critical_path(graph, duration)
        with self.assertRaises(ValueError):
            brute_force_critical_path(graph, duration)

    def test_empty_graph_is_rejected(self):
        with self.assertRaises(ValueError):
            critical_path({}, {})
        with self.assertRaises(ValueError):
            brute_force_critical_path({}, {})

    def test_missing_duration_is_rejected(self):
        graph = {"A": ["B"], "B": []}
        duration = {"A": 2}
        with self.assertRaises(ValueError):
            critical_path(graph, duration)

    def test_unknown_activity_is_rejected(self):
        graph = {"A": ["B"]}
        duration = {"A": 2}
        with self.assertRaises(ValueError):
            critical_path(graph, duration)

    def test_negative_duration_is_rejected(self):
        graph = {"A": []}
        duration = {"A": -2}
        with self.assertRaises(ValueError):
            critical_path(graph, duration)

    def test_duplicate_dependency_is_rejected(self):
        graph = {"A": ["B", "B"], "B": []}
        duration = {"A": 1, "B": 2}
        with self.assertRaises(ValueError):
            critical_path(graph, duration)


if __name__ == "__main__":
    unittest.main()
