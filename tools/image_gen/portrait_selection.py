"""Inventory defaults only. Preserve the dated ledger and explicit reference IDs."""
import re

# Reviewed public metadata only. Private keys and S3 version IDs stay in the vault.
REGISTER = (
    {
        "asset_id": "judges/manoah/portraits/adult/primary/v002",
        "decision": "approved",
        "authority": "Owner",
        "sha256": "857af2d3b7a50f632c0b1b2d828f08d8fe1dbe96d07847f32738138abba8810f",
        "previous_sha256": "5f515c9e1ff614d6981153779ae0c1ccc44826559bfaa9a05e82149a18640c35",
        "manifest_sha256": "b5bce71147317c3db7a7b2ab8fd13e7f400cf937c3e9097e6be0746dbcb88c6f",
        "angle": "frontal",
        "gaze": "toward viewer",
    },
    {
        "asset_id": "judges/samson/portraits/adult/primary/v002",
        "decision": "approved",
        "authority": "Owner",
        "sha256": "d0941cd66a29d1adaaf9d9f2e9eff1c942dcd93a0811618fd40bd52a01e4dfc7",
        "previous_sha256": "3db6c724d581bd7072a05c9e11493df9376d948e14926fe64a4b67026f9cc587",
        "manifest_sha256": "b5bce71147317c3db7a7b2ab8fd13e7f400cf937c3e9097e6be0746dbcb88c6f",
        "angle": "frontal",
        "gaze": "toward viewer",
    },
    {
        "asset_id": "judges/wife-of-manoah/portraits/adult/primary/v002",
        "decision": "approved",
        "authority": "Owner",
        "sha256": "50d5db0fee671bc57fdc91ec235e78c95c5d81b29d458d04fb3df114d21f5d59",
        "previous_sha256": "d6c69de904698d1082a4b6a349dafe42935b373b16b1acc8f87376dc8eea50f7",
        "manifest_sha256": "b5bce71147317c3db7a7b2ab8fd13e7f400cf937c3e9097e6be0746dbcb88c6f",
        "angle": "frontal",
        "gaze": "toward viewer",
    },
)


def resolve(person, stage, slot, pin=None):
    """A pin is an exact historical lookup, never authorization to reuse it."""
    prefix = f"{person['id']}/portraits/{stage}/{slot}/"
    candidates = [v for v in (*person["portraits"], *person.get("approved_revisions", []))
                  if v["asset_id"].rsplit("/", 1)[0] + "/" == prefix]
    if pin is not None:
        return next((v for v in candidates if v["asset_id"] == pin), None)
    if person["state"] not in {"approved", "escalated"}:
        return None
    return max((v for v in candidates if v["decision"] == "approved"),
               key=lambda v: v["asset_id"], default=None)


def index(rows, register=REGISTER):
    """Validate the complete reviewed register before attaching any display choices."""
    people = {p["id"]: p for p in rows}
    staged = {}
    for entry in sorted(register, key=lambda v: v["asset_id"]):
        person, suffix = entry["asset_id"].split("/portraits/")
        stage, slot, version = suffix.split("/")
        if (person not in people or entry["decision"] != "approved"
                or entry["authority"] != "Owner" or not re.fullmatch(r"v[0-9]{3}", version)
                or int(version[1:]) < 2 or not all(re.fullmatch("[0-9a-f]{64}", entry[k])
                    for k in ("sha256", "previous_sha256", "manifest_sha256"))):
            raise ValueError("Invalid owner revision")
        p = people[person]
        new = staged.setdefault(person, [])
        history = p["portraits"] + new
        previous = entry["asset_id"][:-3] + f"{int(version[1:]) - 1:03d}"
        prior = [v for v in history if v["asset_id"] == previous]
        if (len(prior) != 1 or prior[0].get("sha256") not in (None, entry["previous_sha256"])
                or any(v["asset_id"] == entry["asset_id"] for v in history)):
            raise ValueError("Revision collision or predecessor mismatch")
        new.append(dict(entry, stage=stage, slot=slot, version=version))
    for key, revisions in staged.items():
        p = people[key]
        p["approved_revisions"] = revisions
        p["preferred_portraits"] = {}
        for v in revisions:
            current = resolve(p, v["stage"], v["slot"])
            if current:
                p["preferred_portraits"][v["stage"] + "/" + v["slot"]] = current["asset_id"]
