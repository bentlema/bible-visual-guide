"""Local operator CLI for the synthetic AWS sandbox only."""

import argparse
import html
import math
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import boto3

from pipeline import (
    PREFIX,
    REGION,
    STAGES,
    Pipeline,
    canonical,
    decode,
    digest,
    envelope,
    identity,
    now,
    require,
)


def examples(run):
    require(re.fullmatch("[a-z][a-z0-9]{0,30}", run), "use a short alphanumeric run name")
    styles = [
        "watercolor",
        "oil",
        "ink",
        "comic-book",
        "anime",
        "photorealistic",
        "charcoal",
        "engraving",
    ]
    return [
        dict(
            schema=1,
            project="test-patterns",
            subject=f"{run}-{i}",
            version=1,
            kind=["portrait", "landscape", "diagram", "scene"][i % 4],
            style={"id": style, "revision": 1},
            references=[],
            prompt="Synthetic transport check only.",
            metadata={"synthetic": True},
        )
        for i, style in enumerate(styles)
    ]


def ledger(pipeline):
    options = {"ConsistentRead": True}
    while True:
        page = pipeline.table.scan(**options)
        yield from page["Items"]
        if not page.get("LastEvaluatedKey"):
            break
        options["ExclusiveStartKey"] = page["LastEvaluatedKey"]


def health(client):
    """CloudWatch can omit idle series. Never turn missing telemetry into observed zeros."""
    end = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    queries = []
    keys = {}
    for i, stage in enumerate(STAGES):
        for metric in ("Errors", "Throttles", "Invocations"):
            key = f"s{i}{metric}"
            keys[key] = (stage, metric)
            queries.append(
                {
                    "Id": key,
                    "MetricStat": {
                        "Metric": {
                            "Namespace": "AWS/Lambda",
                            "MetricName": metric,
                            "Dimensions": [{"Name": "FunctionName", "Value": f"{PREFIX}-{stage}"}],
                        },
                        "Period": 60,
                        "Stat": "Sum",
                    },
                }
            )
    result = {stage: {"Errors": None, "Throttles": None, "Invocations": None} for stage in STAGES}
    r = client.get_metric_data(
        MetricDataQueries=queries, StartTime=end - timedelta(hours=1), EndTime=end
    )
    for series in r["MetricDataResults"]:
        if series["StatusCode"] == "Complete" and series["Values"]:
            stage, metric = keys[series["Id"]]
            result[stage][metric] = int(sum(series["Values"]))
    return result


def report(pipeline):
    queues = {}
    fields = {
        "visible": "ApproximateNumberOfMessages",
        "in_flight": "ApproximateNumberOfMessagesNotVisible",
        "delayed": "ApproximateNumberOfMessagesDelayed",
    }
    for stage in STAGES:
        for name in (stage, stage + "-deadletter"):
            attrs = pipeline.sqs.get_queue_attributes(
                QueueUrl=pipeline.queue(name), AttributeNames=list(fields.values())
            )["Attributes"]
            queues[name] = {key: int(attrs[value]) for key, value in fields.items()}
    rows = list(ledger(pipeline))
    jobs = [row for row in rows if "stage" in row]
    sheets = {row["pk"].split("#")[1] for row in rows if row["pk"].startswith("sheet#")}
    finished = [row for row in jobs if row["stage"] == len(STAGES)]
    durations = sorted(int(r["times"][-1] - r["created"]) for r in finished)
    at = now()
    incomplete = {r["batch"] for r in jobs} - sheets
    unfinished = [
        dict(
            pk=r["pk"],
            batch=r["batch"],
            stage=STAGES[int(r["stage"])],
            sent=r["sent"],
            age_s=max(0, int((at - r["created"]) / 1000)),
        )
        for r in jobs
        if r["stage"] < len(STAGES)
    ]
    missing = incomplete - {r["batch"] for r in unfinished}
    return dict(
        unfinished=unfinished,
        missing_sheet_replay={r["batch"]: r["pk"] for r in finished if r["batch"] in missing},
        as_of_utc=datetime.fromtimestamp(at / 1000, timezone.utc).isoformat(),
        synthetic_only=True,
        approximate_queues=queues,
        jobs=len(jobs),
        by_stage=dict(Counter((*STAGES, "recorded")[int(r["stage"])] for r in jobs)),
        unique_completions={
            window: sum(at - ms <= r["times"][-1] <= at for r in finished)
            for window, ms in [("1h", 3600000), ("24h", 86400000)]
        },
        latency_ms={
            str(p): durations[math.ceil(p / 100 * len(durations)) - 1] if durations else None
            for p in (50, 95)
        },
        pending_handoffs=sorted(r["pk"] for r in jobs if not r["sent"]),
        oldest_unfinished_seconds=max(
            [0] + [int((at - r["created"]) / 1000) for r in jobs if r["stage"] < len(STAGES)]
        ),
        incomplete_rosters=sorted(incomplete),
        ready_sheet_ids=sorted(sheets),
        pending_review=len(finished),
        provider_calls=0,
    )


def recover(pipeline, pk, batch):
    # Only explicit operator requests, never a blind DLQ loop. This is safe for test data only.
    row = pipeline.get(pk)
    require(row and row.get("batch") == batch, "wrong identity or batch")
    stage = min(int(row["stage"]), len(STAGES) - 1)
    return pipeline.sqs.send_message(
        QueueUrl=pipeline.queue(STAGES[stage]), MessageBody=envelope(dict(row, stage=stage))
    )["MessageId"]


def export(pipeline, batch, target):
    require(re.fullmatch("[0-9a-f]{64}", batch), "invalid batch digest")
    target = Path(target).resolve()
    require(
        not target.is_relative_to(Path(__file__).resolve().parents[2]),
        "choose private scratch outside Git",
    )
    record = pipeline.get("sheet#" + batch)
    require(record, "sheet not ready")
    claims = decode(pipeline.read(record["sheet"]))
    tiles = []
    requests = []
    for item in claims:
        meta = decode(pipeline.read(item["receipt"]))
        req = meta["request"]
        require(
            meta["batch"] == batch
            and meta["final"] == item["final"]
            and identity(req) == item["pk"]
            and meta["owner_decision"] == "pending",
            "mismatched sheet member",
        )
        requests.append(req)
        tiles.append((pipeline.read(item["final"]), item["pk"], req["kind"], req["style"]["id"]))
    require(digest(canonical(requests)) == batch, "wrong roster or order")
    target.mkdir(mode=0o700, parents=False, exist_ok=False)
    output = [
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Transport test</title>',
        "<style>body{font:16px system-ui;margin:4%;color:#163142}main{display:grid;gap:25px;"
        "grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}figure{margin:0;overflow-wrap:anywhere}"
        "img{width:100%;height:160px}small{display:block;color:#425969}</style>",
        "<h1>Synthetic comparison sheet</h1><p>Test colors only · Owner review pending</p><main>",
    ]
    for i, (data, pk, kind, style) in enumerate(tiles, start=1):
        (target / f"{i}.png").write_bytes(data)
        output.append(
            f'<figure><img alt="Test color {i}" src="{i}.png"><figcaption>'
            f"{i}. {html.escape(pk)}<small>{html.escape(kind)} · {html.escape(style)}</small>"
            "</figcaption></figure>"
        )
    (target / "index.html").write_text("\n".join(output + ["</main></html>"]), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile")
    parser.add_argument("--account")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("status")
    modes.add_parser("example").add_argument("run")
    modes.add_parser("submit").add_argument("manifest", type=Path)
    sheet = modes.add_parser("sheet")
    sheet.add_argument("batch")
    sheet.add_argument("directory")
    repair = modes.add_parser("recover")
    repair.add_argument("pk")
    repair.add_argument("batch")
    args = parser.parse_args()
    if args.mode == "example":
        print(canonical(examples(args.run)).decode())
        return
    require(args.profile and args.account, "supply explicit --profile and --account")
    session = boto3.Session(profile_name=args.profile, region_name=REGION)
    account = session.client("sts").get_caller_identity()["Account"]
    require(account == args.account, "unexpected AWS account")
    pipeline = Pipeline(session, account)
    if args.mode == "submit":
        print(pipeline.submit(decode(args.manifest.read_bytes())))
    elif args.mode == "status":
        status = report(pipeline)
        status["lambda_last_hour"] = health(session.client("cloudwatch"))
        print(canonical(status).decode())
    elif args.mode == "recover":
        print(recover(pipeline, args.pk, args.batch))
    else:
        export(pipeline, args.batch, args.directory)


if __name__ == "__main__":
    main()
