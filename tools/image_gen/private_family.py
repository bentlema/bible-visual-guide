"""Owner inspection only. Inputs come from trusted server adapters, never request JSON."""
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256

FAMILY = tuple(f"visual-bible/{name}-adult/v001"
               for name in ("manoah", "samson", "wife-of-manoah"))
MAX_BYTES = 16 * 1024 * 1024


@dataclass(frozen=True)
class Receipt:
    source: str
    key: str
    version: str
    size: int
    digest: str


def read_family(s3, bucket, receipts, scopes):
    """Require verified owner scopes and ledger-filtered receipts. Return all or raise."""
    if not isinstance(scopes, (set, frozenset)) or "visual-bible/review" not in scopes:
        raise PermissionError("Owner review required")
    rows = []
    for source in FAMILY:
        row = receipts.get(source)
        if (not row or row.source != source or row.key != f"final/{source}/image.png"
                or not row.version or row.version in ("null", "latest")
                or type(row.size) is not int or not 0 < row.size <= MAX_BYTES):
            raise ValueError("Missing or invalid family receipt")
        rows.append(row)
    if len({(row.key, row.version) for row in rows}) != len(rows):
        raise ValueError("Duplicate family object")
    return tuple((row.source, _read(s3, bucket, row)) for row in rows)


def _read(s3, bucket, row):
    response = s3.get_object(Bucket=bucket, Key=row.key, VersionId=row.version)
    with closing(response["Body"]) as stream:
        if (response.get("VersionId") != row.version
                or response.get("ContentLength") != row.size
                or response.get("ContentType") != "image/png"
                or response.get("ServerSideEncryption") != "AES256"):
            raise ValueError("Portrait metadata mismatch")
        data = stream.read(row.size + 1)
    if len(data) != row.size or sha256(data).hexdigest() != row.digest:
        raise ValueError("Portrait content mismatch")
    return data
