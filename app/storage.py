"""Image storage for the CMS.

Two back ends, picked with STORAGE_BACKEND:

* ``local`` (default, for development): files are written to ``$DATA_DIR/uploads``
  and served by the app at ``/uploads/<name>``.
* ``s3`` (production): files are written to an S3 bucket (or any S3-compatible
  store such as MinIO / Cloudflare R2 via S3_ENDPOINT_URL) and served straight
  from the bucket or from a CDN in front of it (S3_PUBLIC_BASE_URL).

Content always stores images as ``/uploads/<name>``. That reference is turned
into a real URL at render time with ``url_for_ref``, so switching back ends
never breaks saved pages, and in S3 mode ``/uploads/<name>`` also redirects to
the bucket.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

log = logging.getLogger("csitm.storage")

UPLOAD_PREFIX = "/uploads/"

CONTENT_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml",
}
IMG_EXT = set(CONTENT_TYPES)


def looks_like_image(ext: str, data: bytes) -> bool:
    """Cheap magic-byte check so a renamed file cannot pass as an image."""
    head = data[:1024]
    if ext == ".png":
        return head.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in (".jpg", ".jpeg"):
        return head.startswith(b"\xff\xd8\xff")
    if ext == ".gif":
        return head.startswith((b"GIF87a", b"GIF89a"))
    if ext == ".webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if ext == ".svg":
        return b"<svg" in head.lower()
    return False


class LocalStorage:
    kind = "local"

    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, data: bytes, content_type: str) -> None:
        (self.root / name).write_bytes(data)

    def list(self) -> list[str]:
        return sorted((p.name for p in self.root.iterdir()
                       if p.is_file() and p.suffix.lower() in IMG_EXT), key=str.lower)

    def delete(self, name: str) -> bool:
        target = self.root / Path(name).name
        if target.is_file():
            target.unlink()
            return True
        return False

    def url(self, name: str) -> str:
        return f"{UPLOAD_PREFIX}{name}"

    def describe(self) -> str:
        return f"Local disk ({self.root})"


class S3Storage:
    kind = "s3"

    def __init__(self, bucket: str, region: str = "", prefix: str = "uploads/",
                 public_base_url: str = "", endpoint_url: str = "", acl: str = "",
                 cache_control: str = "public, max-age=31536000, immutable", client=None):
        if not bucket:
            raise RuntimeError("STORAGE_BACKEND=s3 needs S3_BUCKET to be set")
        self.bucket = bucket
        self.region = region
        self.prefix = (prefix.strip("/") + "/") if prefix.strip("/") else ""
        self.endpoint_url = endpoint_url.rstrip("/")
        self.acl = acl
        self.cache_control = cache_control
        if public_base_url:
            self.base = public_base_url.rstrip("/")
        elif self.endpoint_url:                      # MinIO / R2 style: path addressing
            self.base = f"{self.endpoint_url}/{bucket}"
        elif region and region != "us-east-1":
            self.base = f"https://{bucket}.s3.{region}.amazonaws.com"
        else:
            self.base = f"https://{bucket}.s3.amazonaws.com"
        self._client = client

    @property
    def client(self):
        if self._client is None:
            import boto3                                # only needed in S3 mode
            from botocore.config import Config
            kw = {"config": Config(retries={"max_attempts": 3, "mode": "standard"})}
            if self.region:
                kw["region_name"] = self.region
            if self.endpoint_url:
                kw["endpoint_url"] = self.endpoint_url
            # Credentials come from the usual AWS chain: env vars, ~/.aws, or an IAM role.
            self._client = boto3.client("s3", **kw)
        return self._client

    def key(self, name: str) -> str:
        return f"{self.prefix}{Path(name).name}"

    def save(self, name: str, data: bytes, content_type: str) -> None:
        extra = {"ContentType": content_type, "CacheControl": self.cache_control}
        if self.acl:
            extra["ACL"] = self.acl
        self.client.put_object(Bucket=self.bucket, Key=self.key(name), Body=data, **extra)

    def list(self) -> list[str]:
        names = []
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=self.bucket, Prefix=self.prefix):
            for obj in page.get("Contents", []):
                name = obj["Key"][len(self.prefix):]
                if name and "/" not in name and Path(name).suffix.lower() in IMG_EXT:
                    names.append(name)
        return sorted(names, key=str.lower)

    def delete(self, name: str) -> bool:
        self.client.delete_object(Bucket=self.bucket, Key=self.key(name))
        return True

    def url(self, name: str) -> str:
        return f"{self.base}/{self.key(name)}"

    def describe(self) -> str:
        return f"Amazon S3 bucket '{self.bucket}' ({self.base}/{self.prefix})"


def from_env(data_dir: Path):
    backend = os.getenv("STORAGE_BACKEND", "local").strip().lower()
    if backend == "s3":
        store = S3Storage(
            bucket=os.getenv("S3_BUCKET", "").strip(),
            region=os.getenv("S3_REGION", os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", ""))).strip(),
            prefix=os.getenv("S3_PREFIX", "uploads/"),
            public_base_url=os.getenv("S3_PUBLIC_BASE_URL", "").strip(),
            endpoint_url=os.getenv("S3_ENDPOINT_URL", "").strip(),
            acl=os.getenv("S3_OBJECT_ACL", "").strip(),
        )
    elif backend == "local":
        store = LocalStorage(Path(data_dir) / "uploads")
    else:
        raise RuntimeError(f"Unknown STORAGE_BACKEND '{backend}' (use 'local' or 's3')")
    log.info("Image storage: %s", store.describe())
    return store


def name_from_ref(ref: str) -> str | None:
    """'/uploads/abc-photo.png' -> 'abc-photo.png'; anything else -> None."""
    if isinstance(ref, str) and ref.startswith(UPLOAD_PREFIX):
        name = Path(ref[len(UPLOAD_PREFIX):]).name
        return name or None
    return None


def url_for_ref(store, ref: str) -> str:
    """Turn a stored image reference into the URL the browser should load."""
    if not ref:
        return ""
    name = name_from_ref(ref)
    return store.url(name) if name else ref


def ref_from_url(store, src: str) -> str:
    """Inverse of url_for_ref for images inserted in the rich-text editor:
    a full local/S3/CDN URL of a library image becomes '/uploads/<name>' again."""
    src = (src or "").strip()
    if src.startswith(UPLOAD_PREFIX):
        return src
    prefix = store.url("")                      # '/uploads/' locally, 'https://bucket…/uploads/' on S3
    if prefix and src.startswith(prefix) and "/" not in src[len(prefix):]:
        return UPLOAD_PREFIX + src[len(prefix):]
    if "://" in src and "/uploads/" in src and store.kind == "local":
        return UPLOAD_PREFIX + src.rsplit("/uploads/", 1)[1]     # http://host/uploads/x from the editor
    return src
