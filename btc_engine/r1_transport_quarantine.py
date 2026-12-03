"""Restricted invented quarantine. Authentic persistence remains disabled."""
import base64
import hashlib
import json
import os
import stat
import uuid
from .r1_disabled_market_adapter import review_invented
from .r1_transport_contract import PolicyError, identifier, build, serialize
from .r1_transport_resolver import vetted
from .r1_integrated_offline_boundary import _check_gate
from .r1_disabled_market_adapter import _check_shutdown

def report(interval, now_ms, raw, attempts, *, shutdown, uncertainty_ms=0):
    evidence = review_invented(interval, now_ms, raw, attempts,
                               shutdown=shutdown, uncertainty_ms=uncertainty_ms)
    return dict(evidence, provenance="registered-invented-fixture",
                persisted=False, operationally_verified=False)

def persist(*args, **kwargs):
    raise PermissionError("quarantine persistence disabled")


def _encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _bundle(interval, raw, attempts, shutdown, session, commit):
    """Only the registered literal at its fixed invented clock can be admitted."""
    identifier(session)
    identifier(commit, "commit")
    evidence = report(interval, 1440006000, raw, attempts, shutdown=shutdown)
    metadata = dict(schema="BTC088A-invented-v1", session=session, commit=commit,
        request=serialize(build(interval, 1440006000)).decode("ascii"),
        interval=interval, peer=vetted("8.8.8.8"), peer_port=443,
        tls={"sni":"data-api.binance.vision", "hostname":"data-api.binance.vision",
             "version":"TLSv1.3", "certificate_sha256":hashlib.sha256(b"INVENTED CERTIFICATE").hexdigest(),
             "verification":"offline-substitute-only"},
        receipt_utc="1970-01-17T16:00:06Z", clock_uncertainty_ms=0,
        clock_source="fixed-invented-clock", validation=evidence,
        raw_sha256=hashlib.sha256(raw).hexdigest(), authentic=False, execution_authorized=False)
    content = {"metadata":metadata, "raw_base64":base64.b64encode(raw).decode("ascii")}
    return _encoded(dict(content=content, integrity_sha256=hashlib.sha256(_encoded(content)).hexdigest()))


def _root(root):
    # Windows chmod does not establish a restrictive DACL. Do not pretend it does.
    if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
        raise PermissionError("QUARANTINE_NATIVE_ACL_BACKEND_UNAVAILABLE")
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o700):
            raise PermissionError("QUARANTINE_ROOT_PERMISSIONS")
        return fd
    except BaseException:
        os.close(fd)
        raise


def _read_at(directory, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1
                or not 0 < info.st_size <= 32768):
            raise PolicyError("QUARANTINE_FILE_POLICY")
        chunks = bytearray()
        while len(chunks) <= 32768:
            chunk = os.read(fd, min(4096, 32769-len(chunks)))
            if not chunk:
                break
            chunks.extend(chunk)
        after = os.fstat(fd)
        fields = ("st_dev", "st_ino", "st_mode", "st_uid", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        if len(chunks) != info.st_size or any(getattr(after, key) != getattr(info, key) for key in fields):
            raise PolicyError("QUARANTINE_CHANGED")
        return bytes(chunks)
    finally:
        os.close(fd)


def _persist_invented(root, interval, raw, attempts, *, shutdown, session, commit):
    """Atomic no-overwrite bundle in an existing private temporary test directory.

    No directory creation, authentic admission, ingestion or authority override.
    Linux directory-relative no-follow operations; Windows fails closed.
    """
    _check_gate()
    encoded = _bundle(interval, raw, attempts, shutdown, session, commit)
    if len(encoded) > 32768:
        raise PolicyError("QUARANTINE_BUNDLE_LIMIT")
    directory = _root(root)
    try:
        # Ownership is protected before UUID/name preparation can fail.
        temporary = ".btc088-" + uuid.uuid4().hex + ".tmp"
        final = session + ".json"
        owned = None
        published = False
        try:
            _check_shutdown(shutdown)
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
            try:
                owned = os.fstat(fd)
                offset = 0
                while offset < len(encoded):
                    count = os.write(fd, encoded[offset:])
                    if count <= 0:
                        raise PolicyError("QUARANTINE_WRITE")
                    offset += count
                os.fsync(fd)
            finally:
                os.close(fd)
            _check_shutdown(shutdown)
            _check_gate()
            os.link(temporary, final, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
            published = True
            os.unlink(temporary, dir_fd=directory)
            os.fsync(directory)
            if _read_at(directory, final) != encoded:
                raise PolicyError("QUARANTINE_INTEGRITY")
            _check_shutdown(shutdown)
            _check_gate()
            return {"filename":final, "bundle_sha256":hashlib.sha256(encoded).hexdigest(),
                    "persisted":True, "authentic":False, "operationally_verified":False}
        except BaseException:
            # Only remove this invocation's inode; never pre-existing evidence.
            for name in ((final, temporary) if published else (temporary,)):
                try:
                    current = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if owned is not None and (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino):
                        os.unlink(name, dir_fd=directory)
                except FileNotFoundError:
                    pass
            os.fsync(directory)
            raise
    finally:
        os.close(directory)


def _verify_invented(root, session, expected_sha256, *, shutdown):
    identifier(session)
    _check_gate()
    _check_shutdown(shutdown)
    directory = _root(root)
    try:
        encoded = _read_at(directory, session + ".json")
    finally:
        os.close(directory)
    if hashlib.sha256(encoded).hexdigest() != expected_sha256:
        raise PolicyError("QUARANTINE_INTEGRITY")
    # The digest comes from the admission result, not from untrusted file content.
    _check_shutdown(shutdown)
    _check_gate()
    return {"integrity_valid":True, "authentic":False, "operationally_verified":False}
