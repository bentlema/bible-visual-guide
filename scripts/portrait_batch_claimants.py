"""Single-process broker for one supervised batch. Its lifetime bounds all capabilities."""
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import threading


class BatchClaimants:
    def __init__(self, root, lists):
        self._lists = {slot: tuple(people) for slot, people in lists.items()}
        people = [p for group in self._lists.values() for p in group]
        if (len(lists) != 2 or any(len(group) != 5 for group in self._lists.values())
                or len(set(people)) != 10 or not all(re.fullmatch(r"[a-z0-9-]+", name)
                                                     for name in [*lists, *people])):
            raise ValueError("Expected two distinct slots with disjoint five-person batches")
        self._root = Path(root)
        self._root.mkdir(mode=0o700, exist_ok=False)
        self._issued = {}
        self._lock = threading.Lock()

    def issue(self, slot):
        with self._lock:
            if slot not in self._lists or slot in self._issued:
                raise ValueError("Unknown or previously issued slot")
            token = secrets.token_bytes(32)
            self._issued[slot] = hashlib.sha256(token).digest()
            return token

    def claim(self, slot, token):
        with self._lock:
            digest = self._issued.get(slot)
            if digest is None or not hmac.compare_digest(digest, hashlib.sha256(token).digest()):
                raise ValueError("Invalid or consumed capability")
            directory = self._root / slot
            directory.mkdir(mode=0o700)
            self._issued[slot] = None
            return BoundClaimant(directory, self._lists[slot])


class BoundClaimant:
    def __init__(self, directory, people):
        self.directory = directory
        self._people = iter(people)
        self._current = next(self._people)
        self._staged = None
        self._lock = threading.Lock()

    def stage(self, person, native_bytes, expected_sha256):
        """Store immutable return bytes once. Decoder and receipt checks belong to the publisher."""
        with self._lock:
            if person != self._current or self._staged is not None or not person:
                raise ValueError("Unexpected or already staged person")
            if type(native_bytes) is not bytes or not native_bytes or hashlib.sha256(native_bytes).hexdigest() != expected_sha256:
                raise ValueError("Original digest or bytes invalid")
            path = self.directory / (person + ".original")
            with path.open("xb") as stream:
                stream.write(native_bytes)
                stream.flush()
                os.fsync(stream.fileno())
            directory_fd = os.open(self.directory, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
            self._staged = expected_sha256
            return path

    def acknowledge(self, person, digest):
        """Publisher calls this after the exact staged original has passed durable save CI."""
        with self._lock:
            if not self._staged or person != self._current or digest != self._staged:
                raise ValueError("Wrong staged return")
            self._current = next(self._people, None)
            self._staged = None
