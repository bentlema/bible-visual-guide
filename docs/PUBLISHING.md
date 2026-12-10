# Publishing through the GitHub connection

The worker may use the connected GitHub plugin when a checkout can read the repository but `git push` has no credentials. Do not request or expose a new token merely for this case.

1. Read live `refs/heads/main` and its commit/tree. Keep that exact head as the expected parent.
2. Commit the intended local changes so their bytes have stable Git blob IDs. Inspect the diff; preserve unrelated work.
3. Use `scripts/git_payload.py plan --base BASE_SHA` to list changed paths, modes, blob identities, sizes, and safe text/binary encodings. For a full initial tree, omit `--base`.
4. Read each changed blob with `scripts/git_payload.py blob BLOB_SHA`. Its output is base64 for the exact committed bytes. Large blobs can be read in bounded base64 chunks using `--offset` and `--length`; concatenate the chunks in code before sending them to GitHub. Do not print image payloads into the conversation.
5. Call the GitHub connection's `create_blob` with `encoding: base64` and verify the returned SHA equals the local blob SHA. Immutable blob uploads can be retried after an uncertain response without creating a different object.
6. Create a tree on the inspected remote base tree, using the exact changed paths/modes/blob SHAs. For a deletion, use a null SHA. Create a commit whose parent is the inspected head.
7. Move `main` using `update_ref`, `force: false`, and the inspected `expected_sha`. If it fails or the response is uncertain, inspect live main before doing anything else. Never overwrite a newer head.
8. Fetch and verify the published tree and relevant files. Synchronize the local checkout to the actual remote commit. Keep a divergent local draft intact and use a fresh checkout when necessary.

The Python helper only exports local Git objects. It does not authenticate, publish, call image generation, or change repository state. Never place API keys or credentials in its payloads or this repository.

For every queue mutation, run `python3 scripts/build_gallery.py` before publication. Include any generated `index.html` change in the same commit as the queue change. Run the full queue regression suite, queue validation, `python3 scripts/build_gallery.py --check`, and collection verification before updating main. Verify push CI for that exact head before the next transition.
