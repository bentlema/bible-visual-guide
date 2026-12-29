"""Executable design for the billable boundary. NOT packaged or called by Lambda.

This test models the durable per-attempt fence, not release approval or shared budget
accounting. Real admission must transact those checks together with the reservation.
"""

import unittest

import boto3
from moto import mock_aws

from pipeline import REGION


def simulate_attempt(table, key, authorized_digest, fake_provider):
    # Only the invocation that observes a successful conditional reservation may dispatch.
    # If the response is lost even before dispatch, the hold is conservative.
    try:
        table.put_item(
            Item={"pk": key, "digest": authorized_digest, "state": "reserved"},
            ConditionExpression="attribute_not_exists(pk)",
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        previous = table.get_item(Key={"pk": key}, ConsistentRead=True)["Item"]
        if previous["digest"] != authorized_digest:
            raise ValueError("different request for reserved identity")
        return previous.get("provider_id", "reconcile")
    provider_id = fake_provider()
    table.update_item(
        Key={"pk": key},
        ConditionExpression="#state=:reserved AND #digest=:digest",
        UpdateExpression="SET #state=:known, provider_id=:id",
        ExpressionAttributeNames={"#state": "state", "#digest": "digest"},
        ExpressionAttributeValues={
            ":reserved": "reserved",
            ":known": "submitted",
            ":digest": authorized_digest,
            ":id": provider_id,
        },
    )
    return provider_id


@mock_aws
class RenderBoundaryTest(unittest.TestCase):
    def test_ambiguous_call_pauses_only_one_identity(self):
        table = boto3.resource("dynamodb", region_name=REGION).create_table(
            TableName="fixture-attempts",
            BillingMode="PAY_PER_REQUEST",
            KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        )
        calls = []

        def lost_response():
            calls.append("a")
            raise TimeoutError

        def known():
            calls.append("b")
            return "fixture-provider-id"

        with self.assertRaises(TimeoutError):
            simulate_attempt(table, "a/v1", "first", lost_response)
        self.assertEqual(simulate_attempt(table, "a/v1", "first", lost_response), "reconcile")
        with self.assertRaises(ValueError):
            simulate_attempt(table, "a/v1", "changed", known)
        for _ in range(2):
            self.assertEqual(simulate_attempt(table, "b/v1", "second", known), "fixture-provider-id")
        self.assertEqual(calls, ["a", "b"])
