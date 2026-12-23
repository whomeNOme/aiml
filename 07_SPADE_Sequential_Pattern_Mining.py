# SPADE-style sequential pattern mining using vertical id-lists.
sequences = [
    [("a",), ("b", "c"), ("d",)],
    [("a", "b"), ("c",), ("d",)],
    [("a",), ("b", "c")],
    [("b",), ("c", "d")],
    [("a",), ("b", "c"), ("d",)],
]
minimum_support = 3

vertical = {}
for sequence_id, sequence in enumerate(sequences):
    for event_id, event in enumerate(sequence):
        for item in event:
            vertical.setdefault(item, set()).add((sequence_id, event_id))


def support(id_list):
    return len({sequence_id for sequence_id, _ in id_list})


def format_pattern(pattern):
    return "<" + " ".join("{" + ",".join(event) + "}" for event in pattern) + ">"


frequent_patterns = {}


def grow(prefix, endpoints):
    last_item = prefix[-1][-1]

    # Itemset extension: add another item to the last event.
    for item in sorted(vertical):
        if item <= last_item:
            continue
        joined = endpoints & vertical[item]
        if support(joined) >= minimum_support:
            candidate = prefix[:-1] + (prefix[-1] + (item,),)
            frequent_patterns[candidate] = support(joined)
            grow(candidate, joined)

    # Sequence extension: add an item in a later event.
    for item in sorted(vertical):
        joined = {
            (sequence_id, later_event)
            for sequence_id, event_id in endpoints
            for later_sequence_id, later_event in vertical[item]
            if sequence_id == later_sequence_id and later_event > event_id
        }
        if support(joined) >= minimum_support:
            candidate = prefix + ((item,),)
            frequent_patterns[candidate] = support(joined)
            grow(candidate, joined)


for item in sorted(vertical):
    if support(vertical[item]) >= minimum_support:
        initial = ((item,),)
        frequent_patterns[initial] = support(vertical[item])
        grow(initial, vertical[item])

print("Vertical id-lists")
for item in sorted(vertical):
    print(f"{item}: {sorted(vertical[item])}")

print(f"\nMinimum support: {minimum_support} sequences")
print("Frequent sequential patterns")
for pattern, pattern_support in sorted(
    frequent_patterns.items(),
    key=lambda pair: (sum(len(event) for event in pair[0]), pair[0]),
):
    print(f"{format_pattern(pattern)} -> support {pattern_support}")
