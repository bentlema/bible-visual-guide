"""Discover sealed owner approvals on inventory refresh. Never change cloud state."""
import base64
import hashlib
import json
import os
import re

import portrait_selection as selection

PREFIX = "art-direction/visual-bible/approved/"
TOKEN = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ASSET = re.compile(rf"({TOKEN})/({TOKEN})/portraits/({TOKEN})/primary/v([0-9]{{3}})")


def require(ok):
    if not ok:
        raise ValueError("Reconcile approval evidence before refreshing inventory")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


class Archive:
    def __init__(self, account):
        import boto3
        from botocore.config import Config

        require(re.fullmatch("[0-9]{12}", account))
        cfg = Config(retries={"total_max_attempts": 1}, ignore_configured_endpoint_urls=True)
        session = boto3.Session(region_name="us-west-2")
        require(session.client("sts", config=cfg).get_caller_identity()["Account"] == account)
        self.s3 = session.client("s3", config=cfg)
        self.table = session.resource("dynamodb", config=cfg).Table("image-gen-render-sandbox")
        self.target = dict(Bucket=f"image-gen-render-sandbox-{account}-us-west-2-an",
                           ExpectedBucketOwner=account)
        require(self.s3.get_bucket_versioning(**self.target).get("Status") == "Enabled")

    def scan(self):
        files = {}
        pages = self.s3.get_paginator("list_object_versions").paginate(
            Prefix=PREFIX, **self.target)
        for page in pages:
            require(not page.get("DeleteMarkers"))
            for obj in page.get("Versions", []):
                key = obj["Key"]
                require(key not in files and obj["IsLatest"] and obj["VersionId"] not in ("", "null"))
                files[key] = (obj["VersionId"], obj["Size"])
        return files

    def read(self, key, version):
        response = self.s3.get_object(**self.target, Key=key, VersionId=version,
                                      ChecksumMode="ENABLED")
        with response["Body"] as stream:
            raw = stream.read(1048577)
        require(response["VersionId"] == version and response["ContentType"] == "application/json"
                and response["ServerSideEncryption"] == "AES256"
                and response["ChecksumSHA256"] == base64.b64encode(hashlib.sha256(raw).digest()).decode())
        return raw

    def head(self, key, version):
        result = self.s3.head_object(**self.target, Key=key, VersionId=version,
                                     ChecksumMode="ENABLED")
        require(result["ServerSideEncryption"] == "AES256")
        return dict(key=key, version=result["VersionId"], bytes=result["ContentLength"],
                    mime=result["ContentType"],
                    sha256=base64.b64decode(result["ChecksumSHA256"], validate=True).hex())

    def get(self, pk):
        return self.table.get_item(Key={"pk": pk}, ConsistentRead=True).get("Item")


def refresh(rows, archive, baseline=None):
    if baseline is None:
        baseline = selection.REGISTER
    files = archive.scan()
    existing = {v["asset_id"]: v for p in rows for v in p.get("approved_revisions", [])}
    reviewed = {v["asset_id"]: v for v in baseline}
    pins, entries, checks = {}, {}, {}

    def lookup(key):
        if key not in checks:
            checks[key] = archive.get(key)
        return checks[key]

    for path, (version, size) in sorted(files.items()):
        if not path.endswith(".json"):
            continue
        require(0 < size <= 1048576)
        raw = archive.read(path, version)
        require(len(raw) == size)
        doc = json.loads(raw, object_pairs_hook=unique)
        require(doc["schema"] == 1 and doc["project"] == "visual-bible"
                and doc["owner"] == "Mark Bentley" and doc["decision"] == "approve"
                and doc["existing_references"] == "unchanged"
                and doc["publication_authorized"] is False and doc["portraits"])
        for item in doc["portraits"]:
            asset = item["asset_id"]
            match = ASSET.fullmatch(asset)
            require(match and asset not in entries and item["decision"] == "approve")
            book, person, stage, number = match.groups()
            require(path.startswith(PREFIX + book + "/") and int(number) >= 2)
            image = item["original"]
            key = PREFIX + asset.replace("/portraits/", "/") + "/image.png"
            require(image["key"] == key and image["mime"] == "image/png"
                    and 0 < image["bytes"] <= 16777216
                    and files.get(key) == (image["version"], image["bytes"])
                    and archive.head(key, image["version"]) == image)
            job = f"visual-bible/{person}-{stage}/v"
            require(lookup("hold#visual-bible#" + person) is None
                    and lookup("job#" + job + number) is None)
            if int(number) == 2:
                row = lookup("job#" + job + "001")
                require(row and row["job"] == job + "001" and row["person_id"] == person
                        and row["stage"] == "recorded" and "blocked" not in row)
                pins[asset[:-3] + "001"] = row["artifacts"]["final"]
            pins[asset] = image
            entries[asset] = (item["predecessor"], hashlib.sha256(raw).hexdigest())

    require(reviewed.keys() <= entries.keys() and existing.keys() <= entries.keys())
    revisions = []
    for asset, (previous, digest) in entries.items():
        parent = asset[:-3] + f"{int(asset[-3:])-1:03d}"
        require(parent in pins and all(previous[k] == pins[parent][k]
                for k in ("key", "version", "bytes", "sha256")))
        entry = dict(asset_id=asset, decision="approved", authority="Owner",
                     sha256=pins[asset]["sha256"], previous_sha256=previous["sha256"],
                     manifest_sha256=digest)
        if asset in reviewed:
            require(all(reviewed[asset][k] == v for k, v in entry.items()))
            entry = reviewed[asset]
        if asset in existing:
            require(all(existing[asset][k] == v for k, v in entry.items()))
        revisions.append(entry)
    require(files == archive.scan() and all(archive.get(k) == v for k, v in checks.items()))
    selection.index(rows, revisions)


def apply(rows):
    account = os.environ.get("GUIDE_INVENTORY_AWS_ACCOUNT")
    if account is None:
        selection.index(rows)
    else:
        refresh(rows, Archive(account))
