def _update(state, value):
    cur, best = state
    cur = max(value, cur + value)
    best = max(best, cur)
    return cur, best


def _max_subarray(arr):
    cur = best = arr[0]
    idx = 1
    n = len(arr)
    while idx < n:
        cur, best = _update((cur, best), arr[idx])
        idx += 1
    return best


def _run():
    from collections import deque
    data = deque([-2, 1, -3, 4, -1, 2, 1, -5, 4, 3])
    print(_max_subarray(list(data)))


if __name__ == "__main__":
    _run()