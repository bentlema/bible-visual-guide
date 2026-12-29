"""A deterministic SQS transport rehearsal. No image model, credential or live adapter."""

import base64
import hashlib
import json
import re
import struct
import time
import zlib
from decimal import Decimal

from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError

STAGES = ("incoming-requests", "candidates", "reviewed", "completed")
PREFIX = "image-gen-sandbox"
REGION = "us-west-2"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    def integer(number):
        if isinstance(number, Decimal) and number == int(number):
            return int(number)
        raise TypeError("unsupported value")

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
        default=integer,
    ).encode()


def decode(data):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON key")
        return obj

    return json.loads(data, object_pairs_hook=unique)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(request):
    require(
        isinstance(request, dict)
        and set(request)
        == {
            "schema",
            "project",
            "subject",
            "version",
            "kind",
            "style",
            "prompt",
            "references",
            "metadata",
        },
        "wrong request fields",
    )
    require(type(request["schema"]) is int and request["schema"] == 1, "unsupported schema")
    for key, size in (("project", 64), ("subject", 180)):
        value = request[key]
        require(
            isinstance(value, str)
            and 1 <= len(value) <= size
            and re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", value),
            "invalid " + key,
        )
    version = request["version"]
    require(type(version) is int and 1 <= version <= 999999, "invalid version")
    require(
        isinstance(request["metadata"], dict)
        and isinstance(request["references"], list)
        and isinstance(request["style"], dict),
        "invalid metadata, references or style",
    )
    for value in (request["kind"], request["prompt"], request["style"].get("id")):
        require(isinstance(value, str) and value.strip(), "missing kind, prompt or style")
    require(len(canonical(request)) <= 512 * 1024, "request too large")
    return f"{request['project']}/{request['subject']}/v{version:03d}"


def check_sandbox(request):
    key = identity(request)
    require(
        request["project"] != "visual-bible"
        and request["metadata"].get("synthetic") is True
        and not request["metadata"].get("preview_only")
        and not request["metadata"].get("render_authorized"),
        "only explicit synthetic fixtures may enter this sandbox",
    )
    return key


def fixture(sha):
    """Small, deterministic PNG test swatch. Deliberately insensitive to prompt semantics."""

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    rgb = bytes.fromhex(sha[:6])
    pixels = (b"\0" + rgb * 16) * 16
    # One stored DEFLATE block gives stable bytes across zlib releases.
    payload = (
        b"\x78\x01\x01"
        + struct.pack("<HH", len(pixels), 65535 - len(pixels))
        + pixels
        + struct.pack(">I", zlib.adler32(pixels))
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", payload)
        + chunk(b"IEND", b"")
    )


def envelope(row):
    return canonical(
        {
            "schema": 1,
            "pk": row["pk"],
            "batch": row["batch"],
            "stage": row["stage"],
            "sha256": row["request"]["sha256"],
        }
    ).decode()


def now():
    return time.time_ns() // 1_000_000


class Pipeline:
    def __init__(self, session, owner):
        require(re.fullmatch(r"\d{12}", owner), "invalid account")
        self.bucket = f"{PREFIX}-{owner}-{REGION}-an"
        self.owner = owner
        self.s3 = session.client("s3", region_name=REGION)
        self.sqs = session.client("sqs", region_name=REGION)
        self.ddb = session.client("dynamodb", region_name=REGION)
        self.table = session.resource("dynamodb", region_name=REGION).Table(PREFIX)

    def queue(self, stage):
        return self.sqs.get_queue_url(QueueName=f"{PREFIX}-{stage}", QueueOwnerAWSAccountId=self.owner)[
            "QueueUrl"
        ]

    def read(self, pin):
        response = self.s3.get_object(
            Bucket=self.bucket, Key=pin["key"], VersionId=pin["version"], ExpectedBucketOwner=self.owner
        )
        data = response["Body"].read()
        require(
            response.get("VersionId") == pin["version"]
            and digest(data) == pin["sha256"]
            and len(data) == pin["bytes"],
            "version or digest mismatch",
        )
        return data

    def write(self, key, data):
        attrs = dict(Bucket=self.bucket, Key=key, ExpectedBucketOwner=self.owner)
        mime = "image/png" if key.endswith(".png") else "application/json"
        try:
            result = self.s3.put_object(
                **attrs,
                Body=data,
                ContentType=mime,
                ChecksumSHA256=base64.b64encode(hashlib.sha256(data).digest()).decode(),
                IfNoneMatch="*",
                ServerSideEncryption="AES256",
            )
        except ClientError as exc:
            if exc.response["ResponseMetadata"]["HTTPStatusCode"] != 412:
                raise
            # Discover the immutable version after a lost reply. Never accept HEAD alone.
            result = self.s3.head_object(**attrs)
        version = result.get("VersionId")
        require(version and version != "null", "versioning required")
        pin = dict(key=key, version=version, sha256=digest(data), bytes=len(data))
        require(self.read(pin) == data, "immutable key conflict")
        return pin

    def get(self, pk):
        return self.table.get_item(Key={"pk": pk}, ConsistentRead=True).get("Item")

    def insert(self, row):
        try:
            self.table.put_item(Item=row, ConditionExpression="attribute_not_exists(pk)")
            return row
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            return self.get(row["pk"])

    def deliver(self, row, url):
        """The pending stage is an outbox in the job row. A send may be repeated."""
        if row["sent"]:
            return
        self.sqs.send_message(QueueUrl=url, MessageBody=envelope(row))
        try:
            self.table.update_item(
                Key={"pk": row["pk"]},
                ConditionExpression="#s = :stage AND #b = :batch",
                UpdateExpression="SET #sent = :yes",
                ExpressionAttributeNames={"#s": "stage", "#sent": "sent", "#b": "batch"},
                ExpressionAttributeValues={":stage": row["stage"], ":batch": row["batch"], ":yes": True},
            )
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            # The consumer already advanced. Never mark its successor as sent.
            latest = self.get(row["pk"])
            require(
                latest["batch"] == row["batch"] and latest["stage"] > row["stage"],
                "unexpected handoff conflict",
            )

    def submit(self, requests):
        require(isinstance(requests, list) and 1 <= len(requests) <= 8, "expected 1 to 8 fixtures")
        roster = [check_sandbox(req) for req in requests]
        require(len(set(roster)) == len(requests), "duplicate identity")
        batch = digest(canonical(requests))
        existing = [self.get(pk) for pk in roster]
        if any(existing):
            require(
                all(row and row["batch"] == batch for row in existing),
                "identity already bound to a different batch",
            )
        else:
            # An interrupted or competing submission can leave orphan request JSON, never a
            # half-reserved roster. Hash-addressed manifests are safe to re-read on a retry.
            serializer = TypeSerializer()
            writes = []
            for pk, req in zip(roster, requests):
                data = canonical(req)
                pin = self.write(f"requests/{digest(data)}.json", data)
                row = dict(
                    pk=pk,
                    batch=batch,
                    roster=roster,
                    request=pin,
                    stage=0,
                    sent=False,
                    created=now(),
                    times=[],
                )
                writes.append(
                    {
                        "Put": {
                            "TableName": PREFIX,
                            "Item": serializer.serialize(row)["M"],
                            "ConditionExpression": "attribute_not_exists(pk)",
                        }
                    }
                )
            try:
                self.ddb.transact_write_items(TransactItems=writes)
            except self.ddb.exceptions.TransactionCanceledException:
                if not all((self.get(pk) or {}).get("batch") == batch for pk in roster):
                    raise
        url = self.queue(STAGES[0])
        for pk in roster:
            row = self.get(pk)
            require(row and row["batch"] == batch, "conflicting request")
            if row["stage"] == 0:
                self.deliver(row, url)
        return batch

    def perform(self, index, row):
        pk, req = row["pk"], row["request"]
        if index == 0:
            request = decode(self.read(req))
            require(check_sandbox(request) == pk, "wrong request")
            return {"original": self.write(f"staging/{pk}/original.png", fixture(req["sha256"]))}
        if index == 1:
            data = self.read(row["original"])
            require(data == fixture(req["sha256"]), "fixture QA failed")
            return {
                "reviewed": self.write(f"reviewed/{pk}/original.png", data),
                "qa": "synthetic-integrity-only",
            }
        if index == 2:
            request = decode(self.read(req))
            data = self.read(row["reviewed"])
            require(
                check_sandbox(request) == pk
                and data == fixture(req["sha256"])
                and row["original"]["sha256"] == digest(data),
                "finalization mismatch",
            )
            final = self.write(f"final/{pk}/original.png", data)
            record = dict(
                request=request,
                batch=row["batch"],
                request_pin=req,
                original=row["original"],
                reviewed=row["reviewed"],
                final=final,
                qa=row["qa"],
                owner_decision="pending",
                synthetic=True,
            )
            return {
                "final": final,
                "receipt": self.write(f"final/{pk}/metadata.json", canonical(record)),
            }
        receipt = decode(self.read(row["receipt"]))
        require(
            receipt["final"] == row["final"]
            and receipt["request_pin"] == req
            and receipt["batch"] == row["batch"]
            and receipt["owner_decision"] == "pending"
            and digest(canonical(receipt["request"])) == req["sha256"]
            and self.read(row["final"]) == fixture(req["sha256"]),
            "completion mismatch",
        )
        return {"owner_decision": "pending"}

    def review(self, row):
        # No worker waits for siblings. The last successful member sees the complete group.
        members = [self.get(pk) for pk in row["roster"]]
        if any(m is None or m["stage"] != len(STAGES) for m in members):
            return
        require(
            all(m["batch"] == row["batch"] and m["roster"] == row["roster"] for m in members),
            "roster mismatch",
        )
        claims = [{k: m[k] for k in ("pk", "final", "receipt")} for m in members]
        sheet = self.write(f"reviews/{row['batch']}/sheet.json", canonical(claims))
        record = self.insert(dict(pk="sheet#" + row["batch"], sheet=sheet, created=now()))
        require(record["sheet"] == sheet, "different sheet at same identity")

    def process(self, stage, body, next_url):
        index = STAGES.index(stage)
        message = decode(body)
        require(type(message.get("stage")) is int and message["stage"] == index, "wrong stage")
        row = self.get(message["pk"])
        require(
            row
            and "stage" in row
            and row["stage"] >= index
            and envelope(dict(row, stage=index)) == body,
            "unexpected event",
        )
        if row["stage"] == index:
            result = self.perform(index, row)
            advanced = dict(
                row,
                **result,
                stage=index + 1,
                sent=index == len(STAGES) - 1,
                times=[*row["times"], now()],
            )
            try:
                self.table.put_item(
                    Item=advanced,
                    ConditionExpression="#s=:i AND #b=:batch",
                    ExpressionAttributeNames={"#s": "stage", "#b": "batch"},
                    ExpressionAttributeValues={":i": index, ":batch": row["batch"]},
                )
                row = advanced
            except self.table.meta.client.exceptions.ConditionalCheckFailedException:
                row = self.get(message["pk"])
                require(
                    row["batch"] == message["batch"] and row["stage"] > index,
                    "unexpected concurrent writer",
                )
        if index == len(STAGES) - 1:
            self.review(row)
        elif row["stage"] == index + 1:
            self.deliver(row, next_url)
