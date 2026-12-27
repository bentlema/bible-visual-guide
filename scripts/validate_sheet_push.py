"""Read-only CI gate for a single derived verification request. No AWS access."""
import os

from series_policy import Packet
from verify_series_asset import git, parse, read_request, require, target


def validate(env):
    head = env["GITHUB_SHA"]
    require(git("rev-parse", "HEAD").decode().strip() == head, "Wrong checkout")
    # Includes event identity, single parent, whole diff, new regular file,
    # UUID, pinned ancestor and exact planned key, size, digest and MIME.
    record, _ = read_request(env)
    request = record["request"]
    asset = request["asset"]
    require(asset["kind"] == "comparison", "Expected a sheet asset")
    key, plan = target(request)
    require(git("ls-tree", head, "--", plan).startswith(b"100644 blob ")
            and git("show", head + ":" + plan) == git("show", request["source_commit"] + ":" + plan),
            "Plan changed since authorization")
    release = parse(git("show", head + ":production/portraits/active-s3.json"))
    packet = Packet(asset["packet_id"], release)
    packet.release(lambda path: git("show", head + ":" + path))
    packet.ordinal(request)
    require([m["person_id"] for m in parse(git("show", head + ":" + plan))["members"]]
            == list(packet.PEOPLE), "Wrong sheet roster")
    require(not git("ls-tree", head, "--", plan.removesuffix("asset-plan.json") + "receipt.json"),
            "Already finalized")
    return key


if __name__ == "__main__":
    print("Validated one planned sheet request", validate(os.environ))
