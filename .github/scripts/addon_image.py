#!/usr/bin/env python3
"""The published image a version of this add-on is installed from.

When `claude-code/config.yaml` names an `image:`, the Supervisor stops building
the add-on on the device and pulls `<image>:<version>` instead. That makes one
fact load-bearing: the image a version is offered from is the image that was
built from the release's tree by this repository's CI and tried before the
release — and an anonymous client can pull it.

The image a release ships is never built for the release. A release pull
request's CI pushes a candidate, `<image>:<version>-rc.<tree>`, built from that
pull request's tree and checked like every other image build, and attests each
digest it pushed. Promoting a candidate (the `promote-image` workflow, run from
main) copies one named digest to `<image>:<version>` only after proving that
digest: its attestations were signed by this repository's CI from a commit whose
tree is the release's tree, its platforms are the ones that tree declares, and
each platform's image carries that version. The tree (not the commit) names a
candidate because a squash merge keeps the tree and changes the commit.

Every registry write goes through `write()` below, which refuses a tag that is
not the role's own: candidate jobs can only write `-rc.<tree>` tags, and only
the promotion writes `<version>`. A published version never moves, and a
registry answer other than "present" or a definite 404 stops a write.

A tree-identical rebuild publishes the same digest under its own candidate tag,
so one digest can carry attestations from several trees' CI. A tree proves a
digest when it is among the trees that built it; `carried` decides whether
what was tried for an earlier tree is still what this tree offers.

Commands:
  name                      print the image config.yaml names; exit 1 if none
  platform <arch>           print the Docker platform an architecture builds for
  plan                      print `publish=true|false` (and `image=` when true)
                            for a GitHub output: a candidate is published only
                            for a release pull request from this repository
                            (env EVENT, TITLE, HEAD_REPO, REPO, BASE_CONFIG,
                            CANARY)
  source-date-epoch         print the build clock (seconds) derived from the
                            Dockerfile's DEBIAN_SNAPSHOT: file times, pip's
                            .pyc stamps and apt all follow that one value
  carried <from> <to>       exit 0 and print `digest=` when what was tried for
                            tree <from> is what tree <to> offers: both
                            candidates are the same image index, <to>'s own CI
                            built it, and nothing the Supervisor reads from the
                            add-on directory but the image does not hold
                            differs (see CARRY_FREE); exit 1, naming the first
                            fact that fails, otherwise
  reproducibility           print, as summary lines, whether earlier candidates of
                            this version built from the same add-on directory
                            have the same digest as HEAD's; it only reports
                            (exit 0), a difference is a build that is not
                            reproducible
  candidate                 print `<image>:<version>-rc.<tree>` for HEAD's tree
  candidate-state <arch>    print `exists=true|false` for that architecture's
                            candidate (true only when it is also attested from
                            this tree; exit 1 for one pushed and never attested);
                            exit 2 if the registry cannot tell
  push-candidate <arch>     push the locally built `<candidate>-<arch>`; print
                            `digest=<platform manifest digest>`
  join-candidate <arches>   join the architectures (a JSON list) into the
                            candidate manifest, or accept this tree's own join
                            already there; print `created=`, `attest=true` and
                            `digest=` (anything else on the tag is refused)
  promote <version> <tree> <digest>
                            publish `<image>:<version>` from a proven candidate
  login                     `docker login` for the image's registry with env
                            ACTOR/TOKEN, only into this repository's own
                            namespace; any other registry gets none (exit 0)
  release-pr                `<image>:<version>` is pullable anonymously and is
                            this tree's proven candidate (the merge gate asks
                            this, through release-gate)
  release-candidate         for a release pull request: this tree's candidate
                            is built, multi-arch, attested and labelled; exit
                            1 when it is not, 2 when the registry cannot say
  release-gate [--detect] <base-tree> <head-tree>
                            exit 0 when head offers the version base offers,
                            or is a release whose image is promoted (as
                            release-pr); the tree ids are of the two commits.
                            --detect only says whether head is a release: 0 no,
                            3 yes, 2 the trees could not be read
  pullable <ref>            exit 0 and print the digest if an anonymous client
                            can pull <ref>, 1 if it cannot (denied or not
                            found), 2 if the registry could not be asked
  offered                   exit 0 when the version config.yaml offers is
                            pullable, or when no image is configured; 1 when
                            it is not; 2 when the registry could not be asked

Env IMAGE_REGISTRY (host[:port]) replaces the registry host of config.yaml's
image wherever this script names it; unset, nothing changes. A registry says
where its tokens come from (GET /v2/), and is spoken to over https except
localhost and 127.0.0.1.

Registry reads use the credentials in env ACTOR/TOKEN when both are set, and an
anonymous token otherwise. Attestations are read with `gh` (env GH_TOKEN); the
repository is env GITHUB_REPOSITORY.
"""

from __future__ import annotations

import base64
import calendar
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from release_notes import RELEASE_TITLE_RE  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = ROOT / "claude-code" / "config.yaml"
DOCKERFILE = ROOT / "claude-code" / "Dockerfile"
# The workflow whose attestations prove a candidate (it builds and checks them).
SIGNER_WORKFLOW = ".github/workflows/ci.yml"
INDEX_TYPES = {
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
}
IMAGE_TYPES = {
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
}
ACCEPT = ", ".join(sorted(INDEX_TYPES) + sorted(IMAGE_TYPES))
# Each architecture the add-on declares, and the platform its image is for.
PLATFORMS = {"amd64": "linux/amd64", "aarch64": "linux/arm64"}
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
TREE_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
REGISTRY_RE = re.compile(r"^[a-z0-9.-]+(?::[0-9]+)?$")
# A registry that is spoken to over plain HTTP, as Docker itself does for its own insecure-registry default.
PLAIN_HTTP_HOSTS = {"localhost", "127.0.0.1"}
CANDIDATE_TAG_RE = re.compile(
    r"^(?P<version>\d+\.\d+\.\d+)-rc\.(?P<tree>[0-9a-f]{40})(?:-(?P<arch>[a-z0-9]+))?$"
)
# registry[:port]/namespace/name:tag — the only form this add-on publishes.
REF_RE = re.compile(r"^(?P<registry>[a-z0-9.-]+(?::[0-9]+)?)/(?P<repo>[a-z0-9._/-]+):(?P<tag>[\w][\w.-]{0,127})$")

# What may differ between two trees while a proof still carries over: everything
# outside the add-on directory (CI, scripts, the repository's own docs), and the
# three documents the Supervisor only displays. Whatever else is in claude-code/
# is either in the image (its digest covers it) or read by the Supervisor
# (config.yaml, apparmor.txt, build.yaml, translations, icons): a change there is
# a different package, and anything unclassified is treated the same way.
TAG_PAGE = 1000
ADDON_DIR = "claude-code/"
CARRY_FREE = {f"{ADDON_DIR}{name}" for name in ("CHANGELOG.md", "DOCS.md", "README.md")}

Get = Callable[[str, dict, str], tuple]
Gh = Callable[[list], tuple]
Run = Callable[[list], int]


class Refused(Exception):
    """A fact the promotion depends on is false or could not be established."""


def load(path: pathlib.Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"{path} does not contain a mapping")
    return data


def image_of(config: dict) -> str | None:
    """The generic (multi-arch) image name; {arch} names are not published here."""
    image = config.get("image")
    if image is None:
        return None
    if not isinstance(image, str) or "{arch}" in image or image != image.lower() or ":" in image:
        raise SystemExit(
            f"config.yaml image '{image}' must be a lower-case generic name without a tag "
            f"or an {{arch}} placeholder: one multi-arch manifest per version is published"
        )
    return image


def is_release_pr(base_version: str | None, head_version: str | None, title: str) -> bool:
    """True for the pull request that moves the version and is titled for it."""
    if head_version is None or base_version == head_version:
        return False
    match = RELEASE_TITLE_RE.match(title.strip())
    return bool(match and match.group(1) == head_version)


def should_publish(env: dict[str, str], config: dict, base_config: dict | None) -> bool:
    if env.get("CANARY", "false") == "true" or image_of(config) is None:
        return False
    if env.get("EVENT") != "pull_request" or env.get("HEAD_REPO") != env.get("REPO"):
        return False
    base_version = str(base_config["version"]) if base_config and "version" in base_config else None
    return is_release_pr(base_version, str(config.get("version")), env.get("TITLE", ""))


def tree_id() -> str:
    out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def candidate_tag(version: str, tree: str) -> str:
    if not VERSION_RE.match(version) or not TREE_RE.match(tree):
        raise SystemExit(f"a candidate is named by a version and a full tree id, not '{version}', '{tree}'")
    return f"{version}-rc.{tree}"


def split_ref(ref: str) -> tuple[str, str, str]:
    match = REF_RE.match(ref)
    if not match:
        raise SystemExit(f"'{ref}' is not registry/name:tag")
    return match.group("registry"), match.group("repo"), match.group("tag")


def guard(ref: str, role: str, version: str, tree: str | None = None) -> None:
    """Refuse a write of `ref` that is not the role's own tag."""
    _, _, tag = split_ref(ref)
    if role == "candidate":
        match = CANDIDATE_TAG_RE.match(tag)
        allowed = bool(match and match["version"] == version and match["tree"] == tree)
    elif role == "release":
        allowed = bool(VERSION_RE.match(tag)) and tag == version
    else:
        allowed = False
    if not allowed:
        raise SystemExit(f"refusing to write {ref}: it is not a {role} tag for {version}")


def _get(url: str, headers: dict, method: str = "GET") -> tuple[int, dict, bytes]:
    request = urllib.request.Request(url, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers or {}), error.read()


def _gh(args: list) -> tuple[int, str, str]:
    done = subprocess.run(["gh", *args], check=False, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def _run(argv: list) -> int:
    # stdout is the step's key=value output (piped into $GITHUB_OUTPUT), so the
    # trace line and the command's own output go to stderr.
    print("+ " + " ".join(argv), file=sys.stderr, flush=True)
    return subprocess.run(argv, check=False, stdout=sys.stderr).returncode


def registry_scheme(registry: str) -> str:
    return "http" if registry.partition(":")[0] in PLAIN_HTTP_HOSTS else "https"


def redirect(image: str | None, env: dict) -> str | None:
    """`image` with the registry host of env IMAGE_REGISTRY, when it is set; unset is the image as it is."""
    host = env.get("IMAGE_REGISTRY", "").strip()
    if not host or image is None:
        return image
    if not REGISTRY_RE.match(host):
        raise SystemExit(f"IMAGE_REGISTRY must be a registry host[:port], not '{host}'")
    return f"{host}/{image.partition('/')[2]}"


def parse_challenge(header: str) -> dict | None:
    """The parameters of a `Bearer realm="…",service="…"` challenge, or None for any other scheme."""
    match = re.match(r"^\s*Bearer\s+(.*)$", header or "", re.IGNORECASE)
    return dict(re.findall(r'(\w+)="([^"]*)"', match.group(1))) if match else None


def auth_token(registry: str, repo: str, get: Get, creds: tuple[str, str] | None = None) -> tuple[int, str | None]:
    """(200, token) or (200, None) when the registry wants none; otherwise (the refusing HTTP status, None).

    The registry says where its tokens come from (GET /v2/, distribution spec); the realm must be the registry's own host."""
    base = f"{registry_scheme(registry)}://{registry}"
    status, headers, _ = get(f"{base}/v2/", {}, "GET")
    if status == 200:
        return 200, None
    challenge = parse_challenge({k.lower(): v for k, v in headers.items()}.get("www-authenticate", ""))
    if status != 401 or not challenge or not challenge.get("realm"):
        return status, None
    realm = urllib.parse.urlsplit(challenge["realm"])
    if realm.netloc != registry or realm.scheme != registry_scheme(registry):
        raise ValueError(f"{registry} sends tokens from {challenge['realm']}, which is not its own host")
    service = challenge.get("service", registry)
    scope = urllib.parse.quote(f"repository:{repo}:pull", safe="")
    headers = {}
    if creds:
        headers["Authorization"] = "Basic " + base64.b64encode(f"{creds[0]}:{creds[1]}".encode()).decode()
    status, _, body = get(f"{challenge['realm']}?service={urllib.parse.quote(service, safe='')}&scope={scope}", headers, "GET")
    if status != 200:
        return status, None
    return 200, json.loads(body)["token"]


def pullable(ref: str, get: Get = _get) -> tuple[int, str]:
    """(0, digest) pullable anonymously; (1, why) denied or missing; (2, why) unknown."""
    registry, repo, tag = split_ref(ref)
    try:
        status, token = auth_token(registry, repo, get)
        if status in (401, 403):
            return 1, f"{registry}/{repo} refuses anonymous pulls (HTTP {status}): missing or not public"
        if status != 200:
            return 2, f"token request for {repo} answered HTTP {status}"
        headers = {"Accept": ACCEPT, **({"Authorization": f"Bearer {token}"} if token else {})}
        status, headers, _ = get(f"{registry_scheme(registry)}://{registry}/v2/{repo}/manifests/{tag}", headers, "HEAD")
    except (OSError, ValueError, KeyError) as error:
        return 2, f"could not ask {registry} about {ref}: {error}"
    if status in (401, 403, 404):
        return 1, f"{ref} is not pullable anonymously (HTTP {status})"
    if status != 200:
        return 2, f"{ref}: manifest request answered HTTP {status}"
    digest = {k.lower(): v for k, v in headers.items()}.get("docker-content-digest")
    if not digest:
        return 2, f"{ref}: the registry answered without a digest"
    return 0, digest


class Registry:
    """Reads one repository of a registry; only a 404 means 'absent'."""

    def __init__(self, image: str, auth: tuple[str, str] | None = None, get: Get = _get):
        self.registry, _, self.repo = image.partition("/")
        self.image = image
        self.auth = auth
        self.get = get
        self._token: str | None = None

    def _bearer(self) -> str | None:
        if self._token is None:
            status, token = auth_token(self.registry, self.repo, self.get, self.auth)
            if status != 200:
                raise Refused(f"{self.registry} refused a token for {self.repo} (HTTP {status})")
            self._token = token or ""
        return self._token or None

    def _fetch(self, kind: str, reference: str) -> tuple[str, str, bytes]:
        """('present', digest, body) | ('absent', why, b'') | ('unknown', why, b'')."""
        where = f"{self.image}{'@' if reference.startswith('sha256:') else ':'}{reference}"
        try:
            token = self._bearer()
            status, headers, body = self.get(
                f"{registry_scheme(self.registry)}://{self.registry}/v2/{self.repo}/{kind}/{reference}",
                {"Accept": ACCEPT, **({"Authorization": f"Bearer {token}"} if token else {})}, "GET")
        except (OSError, ValueError, KeyError, Refused) as error:
            return "unknown", f"could not ask about {where}: {error}", b""
        if status == 404:
            return "absent", f"{where} does not exist (HTTP 404)", b""
        if status != 200:
            return "unknown", f"{where}: the registry answered HTTP {status}", b""
        digest = "sha256:" + hashlib.sha256(body).hexdigest()
        stated = {k.lower(): v for k, v in headers.items()}.get("docker-content-digest")
        if stated and stated != digest:
            return "unknown", f"{where}: the registry states {stated} for content that is {digest}", b""
        if reference.startswith("sha256:") and reference != digest:
            return "unknown", f"{where}: the registry served content that is {digest}", b""
        return "present", digest, body

    def manifest(self, reference: str) -> tuple[str, str, bytes]:
        return self._fetch("manifests", reference)

    def blob(self, digest: str) -> bytes:
        state, text, body = self._fetch("blobs", digest)
        if state != "present":
            raise Refused(text)
        return body

    def tags(self) -> tuple[list[str], bool]:
        """(tags, complete): the registry lists at most TAG_PAGE of them in one answer."""
        state, text, body = self._fetch("tags", f"list?n={TAG_PAGE}")
        if state != "present":
            raise Refused(text)
        listed = json.loads(body).get("tags") or []
        return listed, len(listed) < TAG_PAGE

    def require(self, reference: str) -> tuple[str, dict]:
        state, text, body = self.manifest(reference)
        if state != "present":
            raise Refused(text)
        return text, json.loads(body)


def own_namespace(repository: str) -> str:
    """The only place this repository's credentials are sent: its owner's GHCR namespace."""
    return f"ghcr.io/{repository.split('/')[0].lower()}/"


def registry_auth(env: dict, image: str) -> tuple[str, str] | None:
    """ACTOR/TOKEN for `image` only when it is in this repository's own namespace."""
    repository = env.get("GITHUB_REPOSITORY", "")
    if env.get("ACTOR") and env.get("TOKEN") and repository and image.startswith(own_namespace(repository)):
        return env["ACTOR"], env["TOKEN"]
    return None


def platform_digest(registry: Registry, reference: str, platform: str) -> str:
    """The image manifest for `platform` behind `reference` (a pushed tag may be an index)."""
    digest, manifest = registry.require(reference)
    if manifest.get("mediaType") in IMAGE_TYPES:
        return digest
    entries = [m for m in manifest.get("manifests", []) if _platform(m) == platform]
    if len(entries) != 1:
        raise Refused(f"{registry.image}:{reference} has {len(entries)} manifests for {platform}")
    return entries[0]["digest"]


def _platform(entry: dict) -> str:
    platform = entry.get("platform") or {}
    return f"{platform.get('os')}/{platform.get('architecture')}"


def _is_attestation_manifest(entry: dict) -> bool:
    return (entry.get("annotations") or {}).get("vnd.docker.reference.type") == "attestation-manifest"


def gh_json(gh: Gh, args: list) -> object:
    code, out, err = gh(args)
    if code != 0:
        raise Refused(f"gh {' '.join(args[:2])} failed: {err.strip() or out.strip()}")
    try:
        return json.loads(out)
    except ValueError as error:
        raise Refused(f"gh {' '.join(args[:2])} answered something that is not JSON: {error}") from error


def config_at_tree(tree: str, repository: str, gh: Gh) -> dict:
    """claude-code/config.yaml as it is in `tree` (content-addressed, so it is that tree's)."""
    entries = gh_json(gh, ["api", f"repos/{repository}/git/trees/{tree}"])["tree"]
    addon = [e for e in entries if e["path"] == "claude-code" and e["type"] == "tree"]
    if len(addon) != 1:
        raise Refused(f"tree {tree} has no claude-code directory")
    entries = gh_json(gh, ["api", f"repos/{repository}/git/trees/{addon[0]['sha']}"])["tree"]
    blob = [e for e in entries if e["path"] == "config.yaml" and e["type"] == "blob"]
    if len(blob) != 1:
        raise Refused(f"tree {tree} has no claude-code/config.yaml")
    content = gh_json(gh, ["api", f"repos/{repository}/git/blobs/{blob[0]['sha']}"])
    data = yaml.safe_load(base64.b64decode(content["content"]))
    if not isinstance(data, dict):
        raise Refused(f"claude-code/config.yaml in {tree} is not a mapping")
    return data


def attested_trees(image: str, digest: str, repository: str, gh: Gh) -> set[str]:
    """The trees whose CI attested `digest`; refused unless every attestation is ours.

    Each attestation must be signed by this repository's CI workflow from the
    same commit it names as its source, so the workflow that signed is the one
    in that commit's tree — the reviewed one, when that tree is the release's.
    """
    found = gh_json(gh, [
        "attestation", "verify", f"oci://{image}@{digest}",
        "--repo", repository,
        "--signer-workflow", f"{repository}/{SIGNER_WORKFLOW}",
        "--deny-self-hosted-runners",
        "--format", "json",
    ])
    if not isinstance(found, list) or not found:
        raise Refused(f"{image}@{digest} has no attestation from {repository}'s CI")
    trees = set()
    for item in found:
        result = item["verificationResult"]
        certificate = result["signature"]["certificate"]
        subjects = {"sha256:" + s["digest"]["sha256"] for s in result["statement"]["subject"]}
        if digest not in subjects:
            raise Refused(f"an attestation returned for {digest} is about {sorted(subjects)}")
        if certificate.get("sourceRepositoryURI") != f"https://github.com/{repository}":
            raise Refused(f"{digest} was attested from {certificate.get('sourceRepositoryURI')}")
        commit = certificate.get("sourceRepositoryDigest", "")
        if not re.match(r"^[0-9a-f]{40}$", commit) or certificate.get("buildSignerDigest") != commit:
            raise Refused(f"{digest} was attested by a workflow from another commit than its source {commit}")
        trees.add(gh_json(gh, ["api", f"repos/{repository}/git/commits/{commit}"])["tree"]["sha"])
    return trees


def prove(version: str, tree: str, digest: str, repository: str, registry_for, gh: Gh) -> tuple[Registry, list]:
    """The proven candidate's registry, or Refused naming the first fact that fails."""
    if not VERSION_RE.match(version) or not TREE_RE.match(tree) or not DIGEST_RE.match(digest):
        raise Refused(f"want a version, a 40-hex tree and a sha256 digest; got '{version}' '{tree}' '{digest}'")
    config = config_at_tree(tree, repository, gh)
    if str(config.get("version")) != version:
        raise Refused(f"tree {tree} is version {config.get('version')}, not {version}")
    image = image_of(config)
    if image is None:
        raise Refused(f"tree {tree} names no image")
    if not image.startswith(own_namespace(repository)):
        raise Refused(f"tree {tree} names {image}, outside {own_namespace(repository)}")
    arches = [str(a) for a in config.get("arch") or []]
    if not arches or any(a not in PLATFORMS for a in arches):
        raise Refused(f"tree {tree} declares architectures {arches}; platforms are known for {sorted(PLATFORMS)}")
    registry = registry_for(image)

    candidate_digest, _ = registry.require(candidate_tag(version, tree))
    if candidate_digest != digest:
        raise Refused(f"{image}:{candidate_tag(version, tree)} is {candidate_digest}, not {digest}")
    _, index = registry.require(digest)
    if index.get("mediaType") not in INDEX_TYPES:
        raise Refused(f"{image}@{digest} is not a multi-architecture manifest")
    entries = [m for m in index.get("manifests", []) if not _is_attestation_manifest(m)]
    by_platform = {_platform(m): m["digest"] for m in entries}
    want = {PLATFORMS[a]: a for a in arches}
    if len(by_platform) != len(entries) or set(by_platform) != set(want):
        raise Refused(f"{image}@{digest} is for {sorted(_platform(m) for m in entries)}, "
                      f"the tree declares {sorted(want)}")
    if tree not in attested_trees(image, digest, repository, gh):
        raise Refused(f"{image}@{digest} was not attested as built from tree {tree}")
    for platform, arch in sorted(want.items()):
        image_digest = by_platform[platform]
        if tree not in attested_trees(image, image_digest, repository, gh):
            raise Refused(f"{platform} image {image_digest} was not attested as built from tree {tree}")
        _, manifest = registry.require(image_digest)
        labels = (json.loads(registry.blob(manifest["config"]["digest"])).get("config") or {}).get("Labels") or {}
        if labels.get("io.hass.version") != version or labels.get("io.hass.arch") != arch:
            raise Refused(f"{platform} image {image_digest} is labelled "
                          f"{labels.get('io.hass.version')}/{labels.get('io.hass.arch')}, not {version}/{arch}")
    return registry, arches


def tree_files(tree: str, repository: str, gh: Gh) -> dict[str, tuple[str, str]]:
    """path -> (mode, object id) of every file in `tree`; a listing GitHub cut short is refused."""
    found = gh_json(gh, ["api", f"repos/{repository}/git/trees/{tree}?recursive=1"])
    if not isinstance(found, dict) or not isinstance(found.get("tree"), list):
        raise Refused(f"tree {tree} was not listed")
    if found.get("truncated"):
        raise Refused(f"the listing of tree {tree} is incomplete, so a difference could hide in it")
    return {e["path"]: (e["mode"], e["sha"]) for e in found["tree"] if e["type"] != "tree"}


def carried(version: str, from_tree: str, to_tree: str, repository: str, registry_for, gh: Gh) -> str:
    """The digest both trees' candidates share, or Refused naming the first fact that fails.

    Same index digest means the same bytes were built twice; `to_tree` must be
    among the trees whose CI built it (an earlier tree's attestation alone
    never carries). The remaining question is the package around the image.
    """
    for name, tree in (("from", from_tree), ("to", to_tree)):
        if not TREE_RE.match(tree):
            raise Refused(f"the {name} tree must be a full 40-hex tree id, got '{tree}'")
    if from_tree == to_tree:
        raise Refused("the trees are the same: there is nothing to carry over")
    configs = {t: config_at_tree(t, repository, gh) for t in (from_tree, to_tree)}
    if any(str(c.get("version")) != version for c in configs.values()):
        raise Refused(f"the trees are versions {[c.get('version') for c in configs.values()]}, not both {version}")
    image = image_of(configs[to_tree])
    if image is None or image_of(configs[from_tree]) != image:
        raise Refused("the trees do not name one image")
    registry = registry_for(image)
    digests = {}
    for tree in (from_tree, to_tree):
        digests[tree], _ = registry.require(candidate_tag(version, tree))
    if digests[from_tree] != digests[to_tree]:
        raise Refused(f"the candidates differ: {digests[from_tree]} for the first tree, {digests[to_tree]} for the second")
    digest = digests[to_tree]
    prove(version, to_tree, digest, repository, registry_for, gh)
    before, after = tree_files(from_tree, repository, gh), tree_files(to_tree, repository, gh)
    changed = sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))
    blocking = [p for p in changed if p.startswith(ADDON_DIR) and p not in CARRY_FREE]
    if blocking:
        shown = ", ".join(blocking[:5]) + (f" and {len(blocking) - 5} more" if len(blocking) > 5 else "")
        raise Refused(f"the add-on directory differs outside the image and its documents: {shown}")
    return digest


def addon_dir_id(tree: str, repository: str, gh: Gh) -> str:
    """The object id of claude-code/ in `tree`: equal ids are equal directories."""
    entries = gh_json(gh, ["api", f"repos/{repository}/git/trees/{tree}"])["tree"]
    addon = [e["sha"] for e in entries if e["path"] == "claude-code" and e["type"] == "tree"]
    if len(addon) != 1:
        raise Refused(f"tree {tree} has no claude-code directory")
    return addon[0]


def reproducibility(version: str, tree: str, repository: str, registry: Registry, gh: Gh) -> list[str]:
    """What earlier candidates of this version say about this tree's build.

    A build whose add-on directory is the same as an earlier candidate's has
    the same inputs, so it must have the same digest. A difference means
    something outside the tree leaked into the image. Reports only.
    """
    own, _ = registry.require(candidate_tag(version, tree))
    own_dir = addon_dir_id(tree, repository, gh)
    listed, complete = registry.tags()
    others = sorted({m["tree"] for t in listed if (m := CANDIDATE_TAG_RE.match(t)) and m["version"] == version
                     and not m["arch"] and m["tree"] != tree})
    lines = []
    same = 0
    for other in others:
        try:
            if addon_dir_id(other, repository, gh) != own_dir:
                continue
            theirs, _ = registry.require(candidate_tag(version, other))
        except Refused as error:
            lines.append(f"- candidate of tree {other[:12]} could not be compared: {error}")
            continue
        same += 1
        if theirs == own:
            lines.append(f"- reproducible: tree {other[:12]} has the same add-on directory and the same digest {own}")
        else:
            lines.append(f"- **NOT reproducible**: tree {other[:12]} has the same add-on directory but the digest "
                         f"{theirs}, this build is {own}")
    if not same:
        lines.append(f"- no earlier candidate of {version} has this add-on directory: nothing to compare")
    if not complete:
        lines.append(f"- the registry listed {TAG_PAGE} tags, so earlier candidates may be missing from this report")
    return ["**Reproducibility of the candidate**", *lines]


def promote(version: str, tree: str, digest: str, env: dict, registry_for, gh: Gh = _gh, run: Run = _run) -> int:
    """Publish `<image>:<version>` as `digest` once `digest` is proven; never move it."""
    if env.get("GITHUB_REF") != "refs/heads/main":
        print(f"a release is promoted only by main's workflow, not from {env.get('GITHUB_REF')}", file=sys.stderr)
        return 1
    try:
        registry, _ = prove(version, tree, digest, env["GITHUB_REPOSITORY"], registry_for, gh)
    except (Refused, KeyError, ValueError) as error:
        print(f"not promoting {version}: {error}", file=sys.stderr)
        return 1
    released = f"{registry.image}:{version}"
    state, text, _ = registry.manifest(version)
    if state == "present":
        if text == digest:
            print(f"{released} is already {digest}.")
            return 0
        print(f"{released} is already {text}; a published version never moves.", file=sys.stderr)
        return 1
    if state != "absent":
        print(f"not promoting: {text}", file=sys.stderr)
        return 1
    if write(["docker", "buildx", "imagetools", "create", "--tag", released, f"{registry.image}@{digest}"],
             released, "release", version, run=run) != 0:
        return 1
    state, now, _ = registry.manifest(version)
    if state != "present" or now != digest:
        print(f"{released} reads as {state} {now} after the copy, not {digest}", file=sys.stderr)
        return 1
    print(f"{released} = {registry.image}:{candidate_tag(version, tree)} = {digest}")
    return 0


def write(argv: list, ref: str, role: str, version: str, tree: str | None = None, run: Run = _run) -> int:
    """The one place a tag is written; it refuses any tag that is not the role's."""
    guard(ref, role, version, tree)
    return run(argv)


def release_pr(image: str, version: str, tree: str, env: dict, registry_for, gh: Gh = _gh, get: Get = _get) -> int:
    """A release pull request offers `<image>:<version>`: it must be pullable and be this tree's proven candidate."""
    code, text = pullable(f"{image}:{version}", get)
    if code != 0:
        print(f"{image}:{version} is not pullable without credentials ({text}); "
              f"promote this tree's proven candidate first", file=sys.stderr)
        return code
    try:
        prove(version, tree, text, env["GITHUB_REPOSITORY"], registry_for, gh)
    except (Refused, KeyError, ValueError) as error:
        print(f"{image}:{version} is {text}, which is not this tree's proven candidate: {error}",
              file=sys.stderr)
        return 1
    print(f"{image}:{version} is {text}, this tree's proven candidate.")
    return 0


def release_candidate(image: str, version: str, tree: str, env: dict, registry_for, gh: Gh = _gh) -> int:
    """A release pull request is ready to promote: its tree's candidate is built and proven."""
    state, text, _ = registry_for(image).manifest(candidate_tag(version, tree))
    if state == "unknown":
        print(text, file=sys.stderr)
        return 2
    if state == "absent":
        print(f"{text}: this tree's candidate was not built", file=sys.stderr)
        return 1
    try:
        prove(version, tree, text, env["GITHUB_REPOSITORY"], registry_for, gh)
    except (Refused, KeyError, ValueError) as error:
        print(f"{image}:{candidate_tag(version, tree)} is not a proven candidate of this tree: {error}",
              file=sys.stderr)
        return 1
    print(f"{image}:{candidate_tag(version, tree)} is {text}, this tree's proven candidate.")
    return 0


def release_gate(base_tree: str, head_tree: str, env: dict, registry_for, gh: Gh = _gh, get: Get = _get,
                 detect: bool = False) -> int:
    """The merge gate's question: may the head tree land? Only a release has to be promoted first."""
    try:
        repository = env["GITHUB_REPOSITORY"]
        base = config_at_tree(base_tree, repository, gh)
        head = config_at_tree(head_tree, repository, gh)
        version, image = str(head.get("version")), image_of(head)
        base_version, base_image = str(base.get("version")), image_of(base)
    except (Refused, KeyError, ValueError, TypeError, yaml.YAMLError, SystemExit) as error:
        print(f"the offered versions could not be read: {error}", file=sys.stderr)
        return 2
    # What is offered is the version AND the image it is pulled from: a tree that changes either is gated.
    if (version == base_version and image == base_image) or image is None:
        print(f"Version {version} is already offered, or no image is built for it: nothing to promote.")
        return 0
    if detect:
        print(f"Version {version} is new.")
        return 3
    return release_pr(image, version, head_tree, env, registry_for, gh, get)


def login(image: str | None, env: dict, run=None) -> int:
    """`docker login` for the registry of `image`, only into this repository's own namespace; any other gets none."""
    auth = registry_auth(env, image) if image else None
    if auth is None:
        print(f"No login: {image or 'no image'} is not in this repository's own registry namespace.", file=sys.stderr)
        return 0
    registry = image.partition("/")[0]
    run = run or (lambda argv, secret: subprocess.run(argv, input=secret, text=True, check=False).returncode)
    return run(["docker", "login", registry, "-u", auth[0], "--password-stdin"], auth[1])


def source_date_epoch(dockerfile: str) -> int:
    """The UTC time of the Dockerfile's one DEBIAN_SNAPSHOT, in seconds.

    The build clock is a function of the snapshot, never of the day the build
    runs, so the same tree builds the same files on any day.
    """
    found = re.findall(r"^ARG DEBIAN_SNAPSHOT=(\S+)\s*$", dockerfile, flags=re.M)
    if len(found) != 1:
        raise ValueError(f"expected exactly one 'ARG DEBIAN_SNAPSHOT=' with a value, found {len(found)}")
    try:
        return calendar.timegm(time.strptime(found[0], "%Y%m%dT%H%M%SZ"))
    except ValueError as err:
        raise ValueError(f"DEBIAN_SNAPSHOT {found[0]!r} is not a snapshot timestamp (YYYYMMDDTHHMMSSZ)") from err


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    command, rest = argv[0], argv[1:]
    env = dict(os.environ)
    if command == "platform" and len(rest) == 1:
        if rest[0] not in PLATFORMS:
            print(f"No Docker platform is mapped for '{rest[0]}': add it to PLATFORMS rather than "
                  f"dropping the architecture.", file=sys.stderr)
            return 1
        print(PLATFORMS[rest[0]])
        return 0
    if command == "source-date-epoch" and not rest:
        try:
            print(source_date_epoch(DOCKERFILE.read_text()))
        except ValueError as err:
            print(err, file=sys.stderr)
            return 1
        return 0
    config = load(CONFIG)
    image = redirect(image_of(config), env)
    version = str(config.get("version"))

    def registry_for(name: str) -> Registry:
        name = redirect(name, env)
        return Registry(name, registry_auth(env, name))

    if command == "name":
        if image is None:
            return 1
        print(image)
        return 0
    if command == "plan":
        base_path = env.get("BASE_CONFIG", "")
        base = load(pathlib.Path(base_path)) if base_path and pathlib.Path(base_path).is_file() else None
        publish = should_publish(env, config, base)
        print(f"publish={'true' if publish else 'false'}")
        if publish:
            print(f"image={image}")
        return 0
    if command == "login" and not rest:
        return login(image, env)
    if command == "release-gate" and len(rest) in (2, 3) and (len(rest) == 2 or rest[0] == "--detect"):
        return release_gate(rest[-2], rest[-1], env, registry_for, detect=len(rest) == 3)
    if command == "promote" and len(rest) == 3:
        return promote(rest[0], rest[1], rest[2], env, registry_for)
    if command == "pullable" and len(rest) == 1:
        code, text = pullable(rest[0])
        print(text, file=sys.stdout if code == 0 else sys.stderr)
        return code
    if command == "offered":
        if image is None:
            print("config.yaml names no image: the Supervisor builds the add-on on the device.")
            return 0
        code, text = pullable(f"{image}:{version}")
        if code == 0:
            print(f"{image}:{version} is pullable: {text}")
        else:
            print(f"config.yaml offers {version} from {image}, and users cannot pull it: {text}",
                  file=sys.stderr)
        return code
    if image is None:
        print("config.yaml names no image", file=sys.stderr)
        return 1
    tree = tree_id()
    candidate = f"{image}:{candidate_tag(version, tree)}"
    if command == "candidate":
        print(candidate)
        return 0
    if command == "carried" and len(rest) == 2:
        try:
            digest = carried(version, rest[0], rest[1], env["GITHUB_REPOSITORY"], registry_for, _gh)
        except (Refused, KeyError, ValueError) as error:
            print(f"not carried: {error}", file=sys.stderr)
            return 1
        print(f"digest={digest}")
        return 0
    if command == "release-pr":
        return release_pr(image, version, tree, env, registry_for)
    if command == "release-candidate":
        return release_candidate(image, version, tree, env, registry_for)
    registry = registry_for(image)
    if command == "reproducibility" and not rest:
        try:
            print("\n".join(reproducibility(version, tree, env["GITHUB_REPOSITORY"], registry, _gh)))
        except (Refused, KeyError, ValueError) as error:
            print(f"**Reproducibility of the candidate**\n- could not be established: {error}")
        return 0
    if command == "candidate-state" and len(rest) == 1:
        return candidate_state(image, version, tree, rest[0], env, registry, _gh)
    if command == "push-candidate" and len(rest) == 1:
        return push_candidate(registry, version, tree, rest[0])
    if command == "join-candidate" and len(rest) == 1:
        return join_candidate(registry, version, tree, json.loads(rest[0]))
    print(__doc__, file=sys.stderr)
    return 2


def candidate_state(image: str, version: str, tree: str, arch: str, env: dict, registry: Registry, gh: Gh = _gh) -> int:
    """Print `exists=true|false` for one platform candidate; exit 1 for one that was pushed and never attested.

    A platform candidate is published only when its image is also attested
    from this tree: a push whose read-back failed leaves an image with no
    attestation, and a run that treated that tag as done would skip the build,
    the push and the attestation alike, so no later run could prove the tree.
    A pushed tag is never replaced, so that tree cannot be built again; the
    run says so and stops. 2: the registry or the attestation lookup cannot tell.
    """
    tag = f"{candidate_tag(version, tree)}-{arch}"
    state, text, _ = registry.manifest(tag)
    if state == "unknown":
        print(text, file=sys.stderr)
        return 2
    if state == "absent":
        print("exists=false")
        return 0
    try:
        digest = platform_digest(registry, tag, PLATFORMS[arch])
        trees = attested_trees(image, digest, env["GITHUB_REPOSITORY"], gh)
    except Refused as error:
        reason = str(error)
        if "HTTP 404" not in reason and "no attestation" not in reason:
            print(f"{image}:{tag} cannot be checked for its attestation: {reason}", file=sys.stderr)
            return 2
        trees = set()
    if tree not in trees:
        print(f"{image}:{tag} was pushed and never attested from tree {tree}; a pushed candidate is never replaced, "
              f"so change the tree to build it again", file=sys.stderr)
        return 1
    print("exists=true")
    return 0


def push_candidate(registry: Registry, version: str, tree: str, arch: str, run: Run = _run) -> int:
    """Push the checked image for `arch`; a tag that already exists is never replaced."""
    tag = f"{candidate_tag(version, tree)}-{arch}"
    ref = f"{registry.image}:{tag}"
    state, text, _ = registry.manifest(tag)
    if state != "absent":
        print(f"not pushing {ref}: {'it exists' if state == 'present' else text}", file=sys.stderr)
        return 1
    if write(["docker", "push", ref], ref, "candidate", version, tree, run=run) != 0:
        return 1
    try:
        digest = platform_digest(registry, tag, PLATFORMS[arch])
    except Refused as error:
        print(f"pushed {ref} but cannot read it back: {error}", file=sys.stderr)
        return 1
    print(f"digest={digest}")
    return 0


# How long a join waits for the registry to show the manifest it just wrote. A
# registry may answer 404 for a tag for a moment after the write that created it;
# failing on that read left a manifest no run would attest, so the read is retried.
JOIN_READ_WAITS = (1, 2, 4, 8, 15)

# Exactly what `docker buildx imagetools create` writes when it joins single images:
# a manifest that carries anything more is not this tree's join.
JOIN_INDEX_KEYS = {"schemaVersion", "mediaType", "manifests"}
JOIN_ENTRY_KEYS = {"mediaType", "digest", "size", "platform"}


def is_join_of(index: dict, sources: dict[str, str]) -> bool:
    """Whether `index` is the join of `sources` (platform -> image digest) and nothing else."""
    entries = index.get("manifests")
    if index.get("mediaType") not in INDEX_TYPES or set(index) - JOIN_INDEX_KEYS or not isinstance(entries, list):
        return False
    if any(not isinstance(e, dict) or set(e) - JOIN_ENTRY_KEYS or set(e.get("platform") or {}) - {"os", "architecture"}
           for e in entries):
        return False
    return len(entries) == len(sources) and {_platform(e): e.get("digest") for e in entries} == sources


def join_candidate(registry: Registry, version: str, tree: str, arches: list, run: Run = _run,
                   sleep: Callable[[float], None] = time.sleep) -> int:
    """Join each architecture's candidate into one manifest, and say whether this run attests it.

    The manifest is attested by the run that joins it. A run that meets the tag already
    there (a re-run whose first attempt wrote it and then failed) attests it too, but
    only when it is exactly the join of this tree's own architecture images: then it
    is byte for byte what this run would have written. Anything else on the tag is
    refused, and an existing tag is never written over.
    """
    tag = candidate_tag(version, tree)
    ref = f"{registry.image}:{tag}"
    try:
        sources = {PLATFORMS[a]: platform_digest(registry, f"{tag}-{a}", PLATFORMS[a]) for a in arches}
    except (Refused, KeyError) as error:
        print(f"cannot join {ref}: {error}", file=sys.stderr)
        return 1
    state, text, body = registry.manifest(tag)
    created = state == "absent"
    if created:
        if write(["docker", "buildx", "imagetools", "create", "--tag", ref,
                  *[f"{registry.image}@{d}" for d in sources.values()]],
                 ref, "candidate", version, tree, run=run) != 0:
            return 1
        for wait in (*JOIN_READ_WAITS, None):
            state, text, body = registry.manifest(tag)
            if state != "absent" or wait is None:
                break
            print(f"{ref} does not show yet after the join; reading it again in {wait} s", file=sys.stderr)
            sleep(wait)
    if state != "present":
        print(f"{ref} reads as {state}{' after the join' if created else ''}: {text}", file=sys.stderr)
        return 1
    try:
        index = json.loads(body)
    except ValueError:
        index = {}
    if not isinstance(index, dict) or not is_join_of(index, sources):
        print(f"{ref} is {text}, which is not the join of this tree's images {sorted(sources.values())}; "
              f"it is not attested and not written over", file=sys.stderr)
        return 1
    if not created:
        print(f"{ref} exists and is this tree's own join; it is kept and attested by this run.", file=sys.stderr)
    print(f"created={'true' if created else 'false'}")
    print("attest=true")
    print(f"digest={text}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
