"""Replay the bounded packet. Each event is an immutable, isolated Git addition."""
import production_batch as batch
from production_asset_protocol import require


def replay(events, packet=batch):
    charged = saved = 0
    sources = {}
    starts = {}
    for commit, changes in events:
        require(saved < 8, "Packet already complete")
        if charged == saved:
            count = len(changes)
            require(count == 1 or (count == 2 and charged in ((2, 4, 6) if packet is batch else (0, 2, 4, 6))), "Invalid width")
            members = packet.PEOPLE[charged:charged+count]
            for person in members:
                sources[person] = commit
                starts[person] = charged
            charged += count
            folder = "charges"
        else:
            members = [packet.PEOPLE[saved]]
            folder = "receipts"
            saved += 1
        expected = sorted(f"A\t{packet.BASE}/{folder}/{name}.json" for name in members)
        require(changes == expected, "Unexpected, repeated or out-of-order packet event")
    return charged, saved, sources, starts


def authorize(events, slot, source, packet=batch):
    charged, saved, sources, starts = replay(events, packet)
    if slot >= 8:
        require(charged == saved == 8, "Incomplete sheet")
        return 8
    person = packet.PEOPLE[slot]
    require(saved <= slot < charged and sources[person] == source, "Wrong or spent source")
    return starts[person]
