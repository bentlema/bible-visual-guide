"""One message per Lambda invocation. Only a successful return acknowledges it."""

import os
from functools import lru_cache

import boto3

from pipeline import PREFIX, REGION, STAGES, Pipeline, require


@lru_cache(maxsize=1)
def clients(owner):
    return Pipeline(boto3.Session(), owner)


def handler(event, context):
    (record,) = event["Records"]
    stage = os.environ["STAGE"]
    index = STAGES.index(stage)
    owner = os.environ["EXPECTED_BUCKET_OWNER"]
    arn = f"arn:aws:sqs:{REGION}:{owner}:{PREFIX}-{stage}"
    require(
        record["eventSource"] == "aws:sqs"
        and record["eventSourceARN"] == os.environ["SOURCE_QUEUE_ARN"] == arn,
        "unexpected source",
    )
    url = os.environ.get("NEXT_QUEUE_URL", "")
    if index + 1 < len(STAGES):
        name = f"{PREFIX}-{STAGES[index + 1]}"
        require(url == f"https://sqs.{REGION}.amazonaws.com/{owner}/{name}", "wrong destination")
    else:
        require(not url, "unexpected destination")
    pipeline = clients(owner)
    require(
        os.environ["TABLE_NAME"] == PREFIX and os.environ["BUCKET_NAME"] == pipeline.bucket,
        "sandbox resources only",
    )
    pipeline.process(stage, record["body"], url)
