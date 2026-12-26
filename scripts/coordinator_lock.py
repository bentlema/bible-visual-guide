"""Validate the private Coordinator ref and print the next empty commit proposal."""
import json
import re
import sys
import uuid

SEED = "52fb5fdacf94cf709028e35349d94ee3b091703f"
BRANCH = "coordination/000003"


def require(ok):
    if not ok:
        raise ValueError("Busy or unverified Coordinator lock. Stop.")


def transition(commit, action, token):
    require(str(uuid.UUID(token, version=4)) == token)
    require(re.fullmatch("[0-9a-f]{40}", commit["sha"]))
    require(re.fullmatch("[0-9a-f]{40}", commit["tree"]["sha"]))
    if commit["sha"] == SEED:
        require(action == "acquire")
    else:
        match = re.fullmatch(r"000003 (acquire|release) ([0-9a-f-]{36})", commit["message"])
        require(match and len(commit["parents"]) == 1)
        previous = match[2]
        require(str(uuid.UUID(previous, version=4)) == previous)
        if action == "acquire":
            require(match[1] == "release" and token != previous)
        else:
            require(action == "release" and match[1] == "acquire" and token == previous)
    return dict(parent_sha=commit["sha"], tree_sha=commit["tree"]["sha"],
                message=f"000003 {action} {token}")


if __name__ == "__main__":
    print(json.dumps(transition(json.load(sys.stdin), *sys.argv[1:])))
