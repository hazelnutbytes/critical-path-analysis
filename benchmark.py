import csv
import random
import statistics
import time
from pathlib import Path

import matplotlib.pyplot as plt

from critical_path import critical_path
from brute_force import brute_force_critical_path


def make_dag(number_of_activities, edge_probability, seed):
    """Create a random DAG with edges from lower to higher indices."""
    random.seed(seed)

    graph = {i: [] for i in range(number_of_activities)}
    duration = {
        i: random.randint(1, 10)
        for i in range(number_of_activities)
    }

    for i in range(number_of_activities):
        for j in range(i + 1, number_of_activities):
            if random.random() < edge_probability:
                graph[i].append(j)

    return graph, duration


def count_paths(graph, path_limit):
    """
    Count source-to-sink paths.
    Stop counting once the safety limit is exceeded.
    """
    total_paths = 0

    def explore(node):
        nonlocal total_paths

        if total_paths > path_limit:
            return

        if not graph[node]:
            total_paths += 1
            return

        for neighbour in graph[node]:
            explore(neighbour)

            if total_paths > path_limit:
                return

    indegree = {node: 0 for node in graph}

    for node in graph:
        for neighbour in graph[node]:
            indegree[neighbour] += 1

    for node in graph:
        if indegree[node] == 0:
            explore(node)

            if total_paths > path_limit:
                return total_paths

    return total_paths


def measure(function, graph, duration, repeats):
    """Return median execution time."""
    times = []

    for _ in range(repeats):
        start = time.perf_counter()
        function(graph, duration)
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    return statistics.median(times)


def run_benchmarks():
    output_folder = Path("benchmark_output")
    output_folder.mkdir(exist_ok=True)

    sizes = [10, 20, 30, 40]
    densities = [0.15, 0.35, 0.55]

    repeats = 5
    path_limit = 100000

    rows = []

    for density in densities:
        for size in sizes:
            graph, duration = make_dag(
                size,
                density,
                seed=size + int(density * 100),
            )

            # Count paths before deciding whether brute force is safe.
            number_of_paths = count_paths(graph, path_limit)

            # Measure the CPM algorithm.
            fast_result = critical_path(graph, duration)

            fast_time = measure(
                critical_path,
                graph,
                duration,
                repeats,
            )

            # Run brute force only when the path count is manageable.
            if number_of_paths > path_limit:
                slow_time = "SKIPPED"

                print(
                    f"V={size:2}, density={density:.2f}, "
                    f"CPM={fast_time:.6f}s, "
                    f"brute force=SKIPPED "
                    f"(more than {path_limit} paths)"
                )

            else:
                slow_result = brute_force_critical_path(
                    graph,
                    duration,
                )

                # Verify both algorithms produce the same answer.
                assert (
                    fast_result["project_duration"]
                    == slow_result["project_duration"]
                )

                assert {
                    tuple(path)
                    for path in fast_result["critical_paths"]
                } == {
                    tuple(path)
                    for path in slow_result["critical_paths"]
                }

                slow_time = measure(
                    brute_force_critical_path,
                    graph,
                    duration,
                    repeats,
                )

                print(
                    f"V={size:2}, density={density:.2f}, "
                    f"CPM={fast_time:.6f}s, "
                    f"brute force={slow_time:.6f}s"
                )

            rows.append({
                "activities": size,
                "edge_probability": density,
                "edges": sum(len(v) for v in graph.values()),
                "source_to_sink_paths": number_of_paths,
                "repeats": repeats,
                "cpm_median_seconds": fast_time,
                "brute_force_median_seconds": slow_time,
                "project_duration": fast_result["project_duration"],
            })

    # Save benchmark results.
    csv_path = output_folder / "benchmark_results.csv"

    with csv_path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # Generate runtime comparison graphs.
    for density in densities:
        selected = [
            row for row in rows
            if row["edge_probability"] == density
        ]

        completed = [
            row for row in selected
            if isinstance(row["brute_force_median_seconds"], float)
        ]

        plt.figure()

        plt.plot(
            [row["activities"] for row in selected],
            [row["cpm_median_seconds"] for row in selected],
            marker="o",
            label="CPM (topological + dynamic programming)",
        )

        plt.plot(
            [row["activities"] for row in completed],
            [row["brute_force_median_seconds"] for row in completed],
            marker="o",
            label="Brute force (path enumeration)",
        )

        plt.xlabel("Number of activities (V)")
        plt.ylabel("Median execution time (seconds)")
        plt.title(f"Runtime comparison - edge probability {density}")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()

        plt.savefig(
            output_folder / f"runtime_density_{density:.2f}.png"
        )

        plt.close()

    print(f"\nResults saved in: {output_folder.resolve()}")


if __name__ == "__main__":
    run_benchmarks()
