from critical_path import validate_graph


def brute_force_critical_path(graph, duration):
    """
    Baseline approach: enumerate every source-to-sink path.
    This is easy to understand, but can be very slow for large DAGs.
    """
    validate_graph(graph, duration)

    if len(graph) == 0:
        raise ValueError("Graph cannot be empty.")

    # Find activities with no incoming edges (starting activities).
    indegree = {node: 0 for node in graph}

    for node in graph:
        for neighbour in graph[node]:
            indegree[neighbour] += 1

    # Check for cycles using topological sorting.
    remaining_indegree = indegree.copy()
    queue = [node for node in graph if remaining_indegree[node] == 0]
    processed = 0

    while queue:
        node = queue.pop(0)
        processed += 1

        for neighbour in graph[node]:
            remaining_indegree[neighbour] -= 1

            if remaining_indegree[neighbour] == 0:
                queue.append(neighbour)

    if processed != len(graph):
        raise ValueError("Cycle detected. The graph must be a DAG.")

    best_duration = -1
    best_paths = []

    # Explore every possible path, one activity at a time.
    def explore(node, current_path, current_duration):
        nonlocal best_duration, best_paths

        new_path = current_path + [node]
        new_duration = current_duration + duration[node]

        # A path is complete when it reaches an activity with no successors.
        if not graph[node]:
            if new_duration > best_duration:
                best_duration = new_duration
                best_paths = [new_path]
            elif new_duration == best_duration:
                best_paths.append(new_path)
            return

        for neighbour in graph[node]:
            explore(neighbour, new_path, new_duration)

    # Start exploring from every activity with no incoming edges.
    for start in graph:
        if indegree[start] == 0:
            explore(start, [], 0)

    return {
        "project_duration": best_duration,
        "critical_paths": best_paths,
    }


if __name__ == "__main__":
    graph = {
        "A": ["B", "C"],
        "B": ["D"],
        "C": ["E", "F"],
        "D": ["E"],
        "E": [],
        "F": [],
    }

    duration = {
        "A": 3,
        "B": 2,
        "C": 4,
        "D": 5,
        "E": 2,
        "F": 3,
    }

    result = brute_force_critical_path(graph, duration)

    print("Project duration:", result["project_duration"])
    print("Critical path(s):")

    for path in result["critical_paths"]:
        print(" -> ".join(map(str, path)))
