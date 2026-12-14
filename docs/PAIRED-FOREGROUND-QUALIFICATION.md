# Two-claimant foreground qualification

This disposable bridge exercises a reviewed admission, two foreground receivers, a single expected-head publisher, and native-return preservation. It has no scheduled or production command. The ten fixture names are test inputs.

Run from the draft checkout with the project Python dependencies installed.

```sh
python -m unittest discover -s tests -p 'test_portrait_pair*.py'
python tests/fixtures/qualification/foreground_pair_roundtrip.py
python tests/fixtures/qualification/two_slot_publication.py
```

The roundtrip uses the real ledger and manifest in a disposable Git remote, synthetic PNGs and successful simulated CI receipts. The transport test exercises a separate process for attestation, single consumption, wrong-key rejection, durable original staging and global suspension. Two cooperating foreground sessions separately originated 32-byte keys, attested different five-minute challenges and acknowledged receipt from their assigned collaboration paths during a disposable check. Neither challenge included an image request.

## Transport contract

`open_reviewed_pair` accepts an authenticated review pin, a callable that obtains current controls, per-person capability observations, fresh private directories and two already-identified receivers. It checks admission and consumes both fresh attestations before returning a controller. The operator authenticates the execution IDs and review pin before invoking this function. The publisher authenticates exact push CI and rereads main at each charge and save. Native work is relayed by the receiving foreground session. A shell process has no native tool entitlement of its own.

The CLI operations below describe the disposable relay. The trusted coordinator creates a per-slot challenge with `challenge()`. The receiver runs `attest` with the actual execution and session. The controller places a signed request with immutable charge SHA, dispatch ID, exact parameters and expiry in the receiver's slot. On a published request the assigned receiver runs `take` once. The operator must verify its attributable recipient, charge, live controls and parameters before the native tool call. A repeated take fails closed.

```sh
python scripts/portrait_pair_transport.py attest "$challenge_dir" "$key_file" --slot "$slot" --execution "$receiver_id" --session "$session"
python scripts/portrait_pair_transport.py take "$dispatch_dir" "$key_file" --slot "$slot" --session "$session"
python scripts/portrait_pair_transport.py return "$dispatch_dir" "$key_file" --metadata "$metadata_file" --original "$native_original"
```

At native return, preserve the exact local original or decode the returned image data URL directly to bytes in the original claimant's tool execution. Capture its byte count and SHA-256 there. Never re-encode the artwork. Supply the originating URL, submission and return timestamps, outcome, byte count, hash and any reported usage in metadata. The bridge fsyncs a create-once original and directory before publishing its authenticated receipt. The interrupted owner can reconcile the stored original even if receipt creation fails. For an uncertain outcome use `uncertain` with the originating metadata and no original. Stop new grants. Settle already-returned originals separately. An elapsed timeout retains the charge.

## Remaining production work

The shared-host HMAC relay assumes cooperative processes. Directory permissions cannot isolate two sessions running under the same operating-system account. The dry-run key files must never be used for production. Live use needs either isolated identities with a private credential channel or a supported authenticated foreground transport binding each dispatch and its original digest to attributable replies from its admitted execution. Maintain the same receiver through submission and durable return. The coordinator must verify an actual reviewed admission and current control readbacks. An expired observation, ambiguous publication, missing source trace, lost execution or service restriction suspends dispatch. A restart cannot recreate permission to call the provider.

The dry tests establish neither live native callback atomicity nor actual service allowance. The controller cannot make a local file claim atomic with a remote provider call. A crash in that interval requires charge reconciliation. Before production, independently qualify the precise live relay and resulting admission, verify both live participants can retain exact native bytes, and pin the proposed ten identities and implementation. Scheduler A/B holds, paused C and Watchdog, Tubalcain recovery, and the narrative hold remain separate.
