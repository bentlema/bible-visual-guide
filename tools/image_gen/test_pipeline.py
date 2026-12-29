"""Simulate S3, SQS and DynamoDB with Moto. Event polling is explicit in this harness."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from zipfile import ZipFile

import boto3
from moto import mock_aws

import worker
from build import build
from pipeline import (
    PREFIX,
    REGION,
    STAGES,
    Pipeline,
    decode,
    envelope,
    identity,
)
from sandbox import examples, export, health, recover, report


@mock_aws
class PipelineTest(unittest.TestCase):
    def setUp(self):
        session = boto3.Session(region_name=REGION)
        self.owner = session.client("sts").get_caller_identity()["Account"]
        p = self.p = Pipeline(session, self.owner)
        p.table.meta.client.create_table(
            TableName=PREFIX,
            BillingMode="PAY_PER_REQUEST",
            KeySchema=[dict(AttributeName="pk", KeyType="HASH")],
            AttributeDefinitions=[dict(AttributeName="pk", AttributeType="S")],
        )
        p.s3.create_bucket(Bucket=p.bucket, CreateBucketConfiguration={"LocationConstraint": REGION})
        p.s3.put_bucket_versioning(Bucket=p.bucket, VersioningConfiguration={"Status": "Enabled"})
        self.urls = []
        for stage in STAGES:
            for suffix in ("", "-deadletter"):
                p.sqs.create_queue(QueueName=f"{PREFIX}-{stage}{suffix}")
            self.urls.append(p.queue(stage))
        self.urls.append("")
        self.req = examples("probe")[0]
        self.pk = identity(self.req)

    def receive(self, index):
        result = self.p.sqs.receive_message(QueueUrl=self.urls[index], MaxNumberOfMessages=1)
        return result.get("Messages", [None])[0]

    def drain(self):
        for i, stage in enumerate(STAGES):
            while msg := self.receive(i):
                self.p.process(stage, msg["Body"], self.urls[i + 1])
                self.p.sqs.delete_message(QueueUrl=self.urls[i], ReceiptHandle=msg["ReceiptHandle"])

    def versions(self):
        return self.p.s3.list_object_versions(Bucket=self.p.bucket).get("Versions", [])

    def test_end_to_end_and_nonblocking_sheets(self):
        p = self.p
        batch = p.submit(examples("first"))
        p.submit(examples("first"))
        self.drain()
        self.assertEqual(report(p)["ready_sheet_ids"], [batch])
        self.assertEqual(len(self.versions()), 8 * 5 + 1)
        p.submit([self.req])
        self.drain()
        status = report(p)
        self.assertEqual(status["unique_completions"]["1h"], 9)
        self.assertEqual(status["pending_review"], 9)
        self.assertEqual(len(status["ready_sheet_ids"]), 2)
        self.assertEqual(status["pending_handoffs"], [])
        self.assertEqual(sum(v["visible"] for v in status["approximate_queues"].values()), 0)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "review"
            export(p, batch, path)
            self.assertEqual(len(list(path.glob("*.png"))), 8)
            self.assertEqual((path / "index.html").read_text().count("<figure>"), 8)

    def test_overlapping_submissions_cannot_split_a_roster(self):
        p = self.p
        first, second, third = examples("race")[:3]
        commit = p.ddb.transact_write_items

        def competitor(**kwargs):
            with patch.object(p.ddb, "transact_write_items", commit):
                p.submit([second, third])
            return commit(**kwargs)

        with patch.object(p.ddb, "transact_write_items", competitor):
            with self.assertRaises(p.ddb.exceptions.TransactionCanceledException):
                p.submit([first, second])
        self.assertIsNone(p.get(identity(first)))
        self.assertEqual(p.get(identity(second))["batch"], p.get(identity(third))["batch"])
        self.drain()
        self.assertEqual(report(p)["jobs"], 2)

    def test_crash_after_admission_and_before_initial_send(self):
        with patch.object(self.p.sqs, "send_message", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.p.submit([self.req])
        self.assertEqual(report(self.p)["pending_handoffs"], [self.pk])
        self.p.submit([self.req])
        self.drain()
        self.assertEqual(len(self.versions()), 6)

    def test_crash_after_storage_before_ledger_then_after_ledger_before_send(self):
        p = self.p
        p.submit([self.req])
        body = self.receive(0)["Body"]
        with patch.object(p.table, "put_item", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                p.process(STAGES[0], body, self.urls[1])
        self.assertEqual(len(self.versions()), 2)
        with patch.object(p.sqs, "send_message", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                p.process(STAGES[0], body, self.urls[1])
        self.assertFalse(p.get(self.pk)["sent"])
        p.process(STAGES[0], body, self.urls[1])
        self.drain()
        self.assertEqual(p.get(self.pk)["stage"], 4)
        self.assertEqual(len(self.versions()), 6)

    def test_duplicate_send_lost_ack_at_every_stage(self):
        p = self.p
        p.submit([self.req])
        for i, stage in enumerate(STAGES):
            body = self.receive(i)["Body"]
            if i < 3:
                with patch.object(p.table, "update_item", side_effect=TimeoutError):
                    with self.assertRaises(TimeoutError):
                        p.process(stage, body, self.urls[i + 1])
            else:
                with patch.object(p, "review", side_effect=TimeoutError):
                    with self.assertRaises(TimeoutError):
                        p.process(stage, body, "")
            p.process(stage, body, self.urls[i + 1])
            p.process(stage, body, self.urls[i + 1])
        self.drain()
        self.assertEqual(len(self.versions()), 6)
        self.assertEqual(len(p.get(self.pk)["times"]), 4)

    def test_out_of_order_and_delayed_events(self):
        p = self.p
        p.submit([self.req])
        row = p.get(self.pk)
        with self.assertRaises(ValueError):
            p.process(STAGES[1], envelope(dict(row, stage=1)), self.urls[2])
        with self.assertRaises(ValueError):
            p.process(STAGES[0], envelope(dict(row, batch="bad")), self.urls[1])
        self.drain()
        p.process(STAGES[0], envelope(row), self.urls[1])
        self.assertIsNone(self.receive(1))

    def test_two_workers_race_for_the_same_stage(self):
        p = self.p
        p.submit([self.req])
        body = self.receive(0)["Body"]
        perform = p.perform

        def race(index, row):
            with patch.object(p, "perform", perform):
                p.process(STAGES[0], body, self.urls[1])
            return perform(index, row)

        with patch.object(p, "perform", race):
            p.process(STAGES[0], body, self.urls[1])
        self.drain()
        self.assertEqual(len(self.versions()), 6)
        self.assertEqual(p.get(self.pk)["stage"], 4)

    def test_different_bytes_and_changed_request_fail_closed(self):
        p = self.p
        p.submit([self.req])
        with self.assertRaises(ValueError):
            p.submit([dict(self.req, prompt="changed")])
        p.write(f"staging/{self.pk}/original.png", b"wrong bytes")
        with self.assertRaises(ValueError):
            self.drain()
        self.assertEqual(p.get(self.pk)["stage"], 0)
        self.assertIsNone(self.receive(1))

    def test_manual_recovery_after_lost_queue_message(self):
        p = self.p
        batch = p.submit([self.req])
        msg = self.receive(0)
        p.sqs.delete_message(QueueUrl=self.urls[0], ReceiptHandle=msg["ReceiptHandle"])
        with self.assertRaises(ValueError):
            recover(p, self.pk, "other")
        self.assertEqual(report(p)["unfinished"][0]["pk"], self.pk)
        recover(p, self.pk, batch)
        self.drain()
        recover(p, self.pk, batch)
        self.drain()
        self.assertEqual(len(self.versions()), 6)

    def test_aws_handler_binds_source_and_batch_size(self):
        self.p.submit([self.req])
        arn = f"arn:aws:sqs:{REGION}:{self.owner}:{PREFIX}-{STAGES[0]}"
        event = dict(eventSourceARN=arn, eventSource="aws:sqs", body=self.receive(0)["Body"])
        env = dict(
            STAGE=STAGES[0],
            EXPECTED_BUCKET_OWNER=self.owner,
            TABLE_NAME=PREFIX,
            BUCKET_NAME=self.p.bucket,
            NEXT_QUEUE_URL=self.urls[1],
            SOURCE_QUEUE_ARN=arn,
        )
        with patch.dict(os.environ, env), patch.object(worker, "clients", return_value=self.p):
            for records in ([], [event, event], [dict(event, eventSourceARN=arn + "-other")]):
                with self.assertRaises(ValueError):
                    worker.handler({"Records": records}, None)
            worker.handler({"Records": [event]}, None)
        self.assertEqual(self.p.get(self.pk)["stage"], 1)

    def test_sandbox_isolation(self):
        with self.assertRaises(ValueError):
            decode('{"a":1,"a":2}')
        for field in (
            dict(project="visual-bible"),
            dict(subject="../x"),
            dict(version=True),
            dict(metadata={}),
            dict(metadata={"synthetic": True, "preview_only": True}),
        ):
            with self.assertRaises(ValueError):
                self.p.submit([dict(self.req, **field)])
        self.assertFalse(self.versions())


class PackageTest(unittest.TestCase):
    def test_health_distinguishes_missing_from_zero(self):
        cloudwatch = Mock()
        cloudwatch.get_metric_data.return_value = {
            "MetricDataResults": [
                {"Id": "s0Errors", "StatusCode": "Complete", "Values": [0, 0]},
                {"Id": "s1Errors", "StatusCode": "Complete", "Values": [1, 0, 2]},
                {"Id": "s3Errors", "StatusCode": "PartialData", "Values": [0]},
            ]
        }
        values = health(cloudwatch)
        self.assertEqual([values[s]["Errors"] for s in STAGES], [0, 3, None, None])

    def test_deterministic_zip_has_only_runtime_code(self):
        with TemporaryDirectory() as tmp:
            files = [Path(tmp) / name for name in ("one.zip", "two.zip")]
            for path in files:
                build(path)
            self.assertEqual(files[0].read_bytes(), files[1].read_bytes())
            with ZipFile(files[0]) as archive:
                self.assertEqual(archive.namelist(), ["worker.py", "pipeline.py"])
