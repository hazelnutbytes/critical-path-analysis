from collections import deque


def validate_graph(graph, duration):
    """Check that the graph and activity durations are valid."""
    if not isinstance(graph, dict):
        raise ValueError("Graph must be a dictionary.")

    if not graph:
        raise ValueError("Graph cannot be empty.")

    if not isinstance(duration, dict):
        raise ValueError("Duration must be a dictionary.")

    if set(graph) != set(duration):
        raise ValueError("Every activity must have exactly one duration.")

    for activity, neighbours in graph.items():
        if not isinstance(neighbours, list):
            raise ValueError(f"Neighbours of {activity} must be a list.")

        if len(neighbours) != len(set(neighbours)):
            raise ValueError(f"Duplicate dependency found for {activity}.")

        for neighbour in neighbours:
            if neighbour not in graph:
                raise ValueError(f"Unknown activity: {neighbour}")

        value = duration[activity]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"Invalid duration for {activity}.")
        if value < 0:
            raise ValueError(f"Duration cannot be negative: {activity}")


def critical_path(graph, duration):
    """
    Find project duration, ES/EF, LS/LF, slack and every critical path.
    Main CPM algorithm: O(V + E), excluding the time to list all paths.
    """
    validate_graph(graph, duration)

    # dictionary comprehension 
    indegree = {node: 0 for node in graph} 
    for node in graph:
        for neighbour in graph[node]:
            indegree[neighbour] += 1 

    # Kahn's algorithm gives a topological order and detects cycles.
    queue = deque(node for node in graph if indegree[node] == 0) 
    topo = []

    while queue:
        node = queue.popleft()
        topo.append(node)

        for neighbour in graph[node]:
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                queue.append(neighbour)

    if len(topo) != len(graph):  # cycle detection 
        raise ValueError("Cycle detected. The graph must be a DAG.")

    # CRITICAL PATH 
    # Forward pass: calculate earliest start and finish times.
    ES = {node: 0 for node in graph}
    EF = {}

    # using topological order here
    for node in topo:
        EF[node] = ES[node] + duration[node] 

        for neighbour in graph[node]:
            ES[neighbour] = max(ES[neighbour], EF[node])

    project_duration = max(EF.values())

    # Backward pass: calculate latest finish and start times.
    LS = {}
    LF = {}

    for node in reversed(topo):
        if not graph[node]: 
            LF[node] = project_duration 
        else:
            LF[node] = min(LS[neighbour] for neighbour in graph[node])

        LS[node] = LF[node] - duration[node]

    slack = {node: LS[node] - ES[node] for node in graph}

    # Keep only edges that can belong to a longest path.
    critical_predecessors = {node: [] for node in graph}

    for node in graph:
        for neighbour in graph[node]:
            if slack[node] == 0 and slack[neighbour] == 0:
                if EF[node] == ES[neighbour]:
                    critical_predecessors[neighbour].append(node)

    # Reconstruct all paths that finish at the project duration.
    end_nodes = [node for node in graph if not graph[node] and EF[node] == project_duration]

    critical_paths = []

    def build_paths(node, reversed_path):
        predecessors = critical_predecessors[node]

        if not predecessors:
            critical_paths.append(list(reversed(reversed_path)))
            return

        for previous in predecessors:
            build_paths(previous, reversed_path + [previous])

    for end in end_nodes:
        build_paths(end, [end])

    return {
        "topological_order": topo,
        "project_duration": project_duration,
        "ES": ES,
        "EF": EF,
        "LS": LS,
        "LF": LF,
        "slack": slack,
        "critical_paths": critical_paths,
    }


def display_result(result):
    print("Topological order:", result["topological_order"])
    print("Project duration:", result["project_duration"])
    print("Critical path(s):")

    for path in result["critical_paths"]:
        print(" -> ".join(map(str, path)))

    print("\nActivity | ES | EF | LS | LF | Slack")
    for node in result["topological_order"]:
        print(
            f"{node:8} | {result['ES'][node]:2} | "
            f"{result['EF'][node]:2} | {result['LS'][node]:2} | "
            f"{result['LF'][node]:2} | {result['slack'][node]:2}"
        )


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

    display_result(critical_path(graph, duration))
