# IMPORTANT NOTES

- one routing function per node or only one **Conditional Edge** per node, that function decides all possible paths.
```python
def router(state):
    if condition1(state):
        return "a"
    elif condition2(state):
        return "b"
    else:
        return "fallback"

graph.add_conditional_edges(
    "node",
    router,
    {
        "a": "A",
        "b": "B",
        "fallback": "C",
    }
)
```

# How State of the graph managed(or updated)

1. when we return from the node
2. inside the node.
3. state is available throughout the graph

