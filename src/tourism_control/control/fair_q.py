"""Finite-horizon tabular fitted Q iteration on complete simulated transitions."""
from collections import defaultdict
from statistics import mean

ACTIONS = (50, 75, 90, 100)


def fit(transitions, discount=0.95):
    """Fit one capacity regime. Each tuple is (state, action, reward, next_state)."""
    if not 0 <= discount <= 1:
        raise ValueError("discount outside [0, 1]")
    groups = defaultdict(list)
    for state, action, reward, following in transitions:
        if action not in ACTIONS or state[0] not in range(4):
            raise ValueError("invalid action or quarter")
        if (state[0] == 3) != (following is None):
            raise ValueError("only quarter four is terminal")
        if following is not None and following[0] != state[0] + 1:
            raise ValueError("quarters must be consecutive")
        groups[state, action].append((reward, following))
    table = {}
    for q in reversed(range(4)):
        for key, samples in groups.items():
            if key[0][0] == q:
                table[key] = mean(r + (0 if nxt is None else discount * max(
                    table[nxt, a] for a in ACTIONS)) for r, nxt in samples)
    return table


def choose(table, state):
    """Break exact ties in favor of the smaller floor."""
    return max(ACTIONS, key=lambda a: (table[state, a], -a))
