#!/usr/bin/env python3
"""Self-test for addon_image.py — which image a version is installed from.

What matters is what it refuses: publishing a candidate from anything but a
release pull request of this repository, an image name the Supervisor would
resolve differently, calling a version pullable when a device without
credentials could not pull it, and publishing a version from a digest it has
not proven — or over a version that already exists, or when the registry
cannot say whether it does.

Run: python3 .github/scripts/test_addon_image.py
"""

from __future__ import annotations

import base64
import contextlib
import hashlib
import io
import json
import os
import pathlib
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import addon_image  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]

fails = 0


def check(label: str, got, want) -> None:
    global fails
    if got == want:
        print(f"  ok  - {label}")
    else:
        fails += 1
        print(f"  FAIL - {label}: got {got!r}, want {want!r}")


def refused(label: str, config: dict) -> None:
    try:
        addon_image.image_of(config)
    except SystemExit:
        check(label, "refused", "refused")
    else:
        check(label, "accepted", "refused")


print("The image name")
check("no image means a device build", addon_image.image_of({"version": "1.0.0"}), None)
check("a generic name", addon_image.image_of({"image": "ghcr.io/layertm/claude-code"}), "ghcr.io/layertm/claude-code")
refused("an {arch} name", {"image": "ghcr.io/layertm/{arch}-claude-code"})
refused("upper case", {"image": "ghcr.io/LayerTM/claude-code"})
refused("a tag", {"image": "ghcr.io/layertm/claude-code:1.0.0"})

print("Only a release pull request of this repository publishes a candidate")
config = {"version": "1.64.0", "image": "ghcr.io/layertm/claude-code"}
base = {"version": "1.63.3"}
release = {"EVENT": "pull_request", "TITLE": "Release 1.64.0", "HEAD_REPO": "o/r", "REPO": "o/r"}
check("the release pull request", addon_image.should_publish(release, config, base), True)
check("a canary build", addon_image.should_publish({**release, "CANARY": "true"}, config, base), False)
check("a fork", addon_image.should_publish({**release, "HEAD_REPO": "x/r"}, config, base), False)
check("a push", addon_image.should_publish({**release, "EVENT": "push"}, config, base), False)
check("another title", addon_image.should_publish({**release, "TITLE": "Fix a thing"}, config, base), False)
check("a title for another version", addon_image.should_publish({**release, "TITLE": "Release 1.64.01"}, config, base), False)
check("the version did not move", addon_image.should_publish(release, config, {"version": "1.64.0"}), False)
check("no image configured", addon_image.should_publish(release, {"version": "1.64.0"}, base), False)

print("The candidate is named by the full tree")
check("tag", addon_image.candidate_tag("1.64.0", "0123456789abcdef0123456789abcdef01234567"),
      "1.64.0-rc.0123456789abcdef0123456789abcdef01234567")
try:
    addon_image.candidate_tag("1.64.0", "0123456789ab")
    check("a short tree is refused", "accepted", "refused")
except SystemExit:
    check("a short tree is refused", "refused", "refused")


def registry(token_status=200, manifest_status=200, digest="sha256:abc"):
    calls = []

    def get(url, headers, method="GET"):
        calls.append((method, url, headers.get("Authorization")))
        if url.endswith("/v2/"):
            return 401, {"Www-Authenticate": 'Bearer realm="https://ghcr.io/token",service="ghcr.io"'}, b""
        if "/token?" in url:
            return token_status, {}, json.dumps({"token": "t"}).encode()
        return manifest_status, ({"Docker-Content-Digest": digest} if digest else {}), b""

    return get, calls


print("A registry says where its tokens come from")
check("a bearer challenge is parsed", addon_image.parse_challenge('Bearer realm="https://r/token",service="r"'),
      {"realm": "https://r/token", "service": "r"})
check("the scheme is not case sensitive", addon_image.parse_challenge('bearer realm="https://r/t"'), {"realm": "https://r/t"})
check("a basic challenge is not a bearer one", addon_image.parse_challenge('Basic realm="r"'), None)
check("no challenge", addon_image.parse_challenge(""), None)
check("plain HTTP for localhost with a port", addon_image.registry_scheme("localhost:5000"), "http")
check("plain HTTP for 127.0.0.1", addon_image.registry_scheme("127.0.0.1:41000"), "http")
check("https for ghcr", addon_image.registry_scheme("ghcr.io"), "https")
check("https for a host that only starts like localhost", addon_image.registry_scheme("localhost.example.com"), "https")


EMPTY = "sha256:" + hashlib.sha256(b"").hexdigest()


def local_registry(realm=None):
    """A distribution registry on localhost: plain HTTP, no tokens unless `realm` is given."""
    calls = []

    def get(url, headers, method="GET"):
        calls.append((method, url, headers.get("Authorization")))
        if url.endswith("/v2/"):
            if realm is None:
                return 200, {}, b"{}"
            return 401, {"WWW-Authenticate": f'Bearer realm="{realm}",service="local"'}, b""
        if "/token?" in url:
            return 200, {}, json.dumps({"token": "lt"}).encode()
        return 200, {"Docker-Content-Digest": EMPTY}, b""

    return get, calls


get, calls = local_registry()
check("a local registry without tokens is read over plain HTTP, with no token request",
      (addon_image.pullable("localhost:5000/layertm/claude-code:1.64.0", get), [c[1] for c in calls]),
      ((0, EMPTY), ["http://localhost:5000/v2/", "http://localhost:5000/v2/layertm/claude-code/manifests/1.64.0"]))
check("and without an Authorization header", calls[-1][2], None)
get, calls = local_registry(realm="http://localhost:5000/token")
check("a local registry with a realm gets a token from it", (addon_image.pullable("localhost:5000/a/b:1", get)[0], calls[-1][2]), (0, "Bearer lt"))
get, calls = local_registry(realm="https://elsewhere.example/token")
check("a realm on another host is not followed", addon_image.pullable("localhost:5000/a/b:1", get)[0], 2)
check("a realm on another host is asked for nothing", [c[1] for c in calls if "token" in c[1]], [])
get, calls = local_registry()
check("a local registry reads through the Registry class too",
      addon_image.Registry("localhost:5000/a/b", None, get).manifest("1")[:2], ("present", EMPTY))
check("its URLs are plain HTTP", all(c[1].startswith("http://localhost:5000/") for c in calls), True)

print("IMAGE_REGISTRY replaces the registry host of the image")
check("unset leaves the image", addon_image.redirect("ghcr.io/o/addon", {}), "ghcr.io/o/addon")
check("empty leaves the image", addon_image.redirect("ghcr.io/o/addon", {"IMAGE_REGISTRY": " "}), "ghcr.io/o/addon")
check("set replaces the host", addon_image.redirect("ghcr.io/o/addon", {"IMAGE_REGISTRY": "localhost:5000"}), "localhost:5000/o/addon")
check("no image stays none", addon_image.redirect(None, {"IMAGE_REGISTRY": "localhost:5000"}), None)
check("redirecting twice is the same as once", addon_image.redirect("localhost:5000/o/addon", {"IMAGE_REGISTRY": "localhost:5000"}), "localhost:5000/o/addon")
for bad in ("http://localhost:5000", "localhost:5000/x", "a b", "LOCALHOST"):
    try:
        addon_image.redirect("ghcr.io/o/addon", {"IMAGE_REGISTRY": bad})
        check(f"'{bad}' is refused", "accepted", "refused")
    except SystemExit:
        check(f"'{bad}' is refused", "refused", "refused")
check("a redirected candidate may be written (guard accepts a port)",
      addon_image.guard("localhost:5000/o/addon:1.64.0-rc." + "a" * 40, "candidate", "1.64.0", "a" * 40), None)


def cli(argv, env):
    out = io.StringIO()
    saved = dict(os.environ)
    os.environ.pop("IMAGE_REGISTRY", None)
    os.environ.update(env)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = addon_image.main(argv)
    finally:
        os.environ.clear()
        os.environ.update(saved)
    return code, out.getvalue().strip()


real_image = addon_image.image_of(addon_image.load(addon_image.CONFIG))
if real_image:
    check("the script names the image as config.yaml does when nothing is set", cli(["name"], {}), (0, real_image))
    check("the script names it on the redirected registry when it is set",
          cli(["name"], {"IMAGE_REGISTRY": "localhost:5000"}), (0, "localhost:5000/" + real_image.partition("/")[2]))
    code, plain = cli(["candidate"], {})
    code, moved = cli(["candidate"], {"IMAGE_REGISTRY": "localhost:5000"})
    check("a candidate is named on the redirected registry", moved, "localhost:5000/" + plain.partition("/")[2])

print("The login goes only to this repository's own namespace")
logins = []


def fake_login(argv, secret):
    logins.append((argv, secret))
    return 0


own = {"GITHUB_REPOSITORY": "O/r", "ACTOR": "me", "TOKEN": "tok"}
check("the own namespace is logged into", (addon_image.login("ghcr.io/o/addon", own, fake_login), logins),
      (0, [(["docker", "login", "ghcr.io", "-u", "me", "--password-stdin"], "tok")]))
logins.clear()
check("a foreign registry gets no login", (addon_image.login("registry.example/o/addon", own, fake_login), logins), (0, []))
check("a foreign namespace on ghcr gets no login", (addon_image.login("ghcr.io/other/addon", own, fake_login), logins), (0, []))
check("a redirected local registry gets no login", (addon_image.login("localhost:5000/o/addon", own, fake_login), logins), (0, []))
check("no credentials, no login", (addon_image.login("ghcr.io/o/addon", {"GITHUB_REPOSITORY": "o/r"}, fake_login), logins), (0, []))
check("no image, no login", (addon_image.login(None, own, fake_login), logins), (0, []))
check("the token is never on the command line", any("tok" in a for argv, _ in logins for a in argv), False)

print("Pullable means pullable without credentials")
get, calls = registry()
check("found", addon_image.pullable("ghcr.io/layertm/claude-code:1.64.0", get), (0, "sha256:abc"))
check("asks for the manifest by tag", calls[-1][:2], ("HEAD", "https://ghcr.io/v2/layertm/claude-code/manifests/1.64.0"))
check("with the anonymous token", calls[-1][2], "Bearer t")
check("a private or missing package", addon_image.pullable("ghcr.io/a/b:1", registry(token_status=403)[0])[0], 1)
check("a missing tag", addon_image.pullable("ghcr.io/a/b:1", registry(manifest_status=404)[0])[0], 1)
check("a registry error is not 'missing'", addon_image.pullable("ghcr.io/a/b:1", registry(manifest_status=503)[0])[0], 2)
check("a token error is not 'missing'", addon_image.pullable("ghcr.io/a/b:1", registry(token_status=500)[0])[0], 2)
check("no digest is not 'found'", addon_image.pullable("ghcr.io/a/b:1", registry(digest=None)[0])[0], 2)


def unreachable(url, headers, method="GET"):
    raise OSError("network is unreachable")


check("no network is not 'missing'", addon_image.pullable("ghcr.io/a/b:1", unreachable)[0], 2)


# A registry, GitHub and docker that keep their state in memory. Nothing here
# reaches a network; `run` records every write instead of doing it.
VERSION = "1.64.0"
TREE = "a" * 40
OTHER_TREE = "b" * 40
COMMIT = "c" * 40
OTHER_COMMIT = "d" * 40
REPO = "o/r"
IMAGE = "ghcr.io/o/addon"
MAIN = {"GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": REPO}


def _blob(obj) -> tuple[str, bytes]:
    body = json.dumps(obj, sort_keys=True).encode()
    return "sha256:" + hashlib.sha256(body).hexdigest(), body


class World:
    def __init__(self, version=VERSION, arches=("amd64", "aarch64"), labelled=VERSION, tree_version=VERSION):
        self.objects: dict[str, bytes] = {}
        self.tags: dict[str, str] = {}
        self.status: dict[str, int] = {}     # reference -> forced HTTP status
        self.lag: dict[str, int] = {}        # tag -> reads that still miss it after it was written
        self.lag_after_write = 0             # how many reads a freshly written tag is not yet visible to
        self.token_status = 200
        self.writes: list[list] = []
        self.gh_calls: list[list] = []
        self.urls: list[str] = []
        self.attested: dict[str, tuple[str, str, str]] = {}   # digest -> (commit, signer digest, repo URI)
        self.also: dict[str, list[tuple[str, str, str]]] = {}  # more attestations of the same digest
        self.files: dict[str, dict] = {}                      # tree -> {path: sha}; absent = cannot be listed
        self.truncated = False
        self.base_version = "1.63.4"                          # what a tree whose claude-code/ is "addon-base" offers
        self.addon_dir: dict[str, str] = {}                   # tree -> object id of claude-code/
        self.commit_tree = {COMMIT: TREE, OTHER_COMMIT: OTHER_TREE}
        self.tree_config = {"version": tree_version, "image": IMAGE, "arch": ["aarch64", "amd64"]}
        entries = []
        self.platform = {}
        for arch in arches:
            config_digest, config_body = _blob({"config": {"Labels": {"io.hass.version": labelled, "io.hass.arch": arch}}})
            self.objects[config_digest] = config_body
            digest, body = _blob({"mediaType": "application/vnd.docker.distribution.manifest.v2+json",
                                  "config": {"digest": config_digest}})
            self.objects[digest] = body
            self.platform[arch] = digest
            os_arch = addon_image.PLATFORMS[arch].split("/")
            entries.append({"digest": digest, "platform": {"os": os_arch[0], "architecture": os_arch[1]}})
            self.attested[digest] = (COMMIT, COMMIT, f"https://github.com/{REPO}")
        self.index, body = _blob({"mediaType": "application/vnd.oci.image.index.v1+json", "manifests": entries})
        self.objects[self.index] = body
        self.attested[self.index] = (COMMIT, COMMIT, f"https://github.com/{REPO}")
        self.tags[f"{version}-rc.{TREE}"] = self.index

    def get(self, url, headers, method="GET"):
        self.urls.append(url)
        if url.endswith("/v2/"):
            return 401, {"Www-Authenticate": 'Bearer realm="https://ghcr.io/token",service="ghcr.io",scope="x"'}, b""
        if "/token?" in url:
            return self.token_status, {}, json.dumps({"token": "t"}).encode()
        reference = url.rsplit("/", 1)[1]
        if reference.startswith("list?"):
            return 200, {}, json.dumps({"tags": list(self.tags)}).encode()
        if reference in self.status:
            return self.status[reference], {}, b""
        if self.lag.get(reference, 0) > 0:
            self.lag[reference] -= 1
            return 404, {}, b'{"errors":[{"code":"MANIFEST_UNKNOWN"}]}'
        digest = reference if reference.startswith("sha256:") else self.tags.get(reference)
        if digest is None or digest not in self.objects:
            return 404, {}, b'{"errors":[{"code":"MANIFEST_UNKNOWN"}]}'
        return 200, {"Docker-Content-Digest": digest}, b"" if method == "HEAD" else self.objects[digest]

    def registry_for(self, image):
        return addon_image.Registry(image, ("actor", "token"), self.get)

    def gh(self, args):
        self.gh_calls.append(args)
        if args[:2] == ["attestation", "verify"]:
            digest = args[2].rsplit("@", 1)[1]
            if digest not in self.attested:
                return 1, "", "no attestations found"
            return 0, json.dumps([{"verificationResult": {
                "signature": {"certificate": {"sourceRepositoryDigest": commit, "buildSignerDigest": signer,
                                              "sourceRepositoryURI": uri}},
                "statement": {"subject": [{"name": IMAGE, "digest": {"sha256": digest.split(":")[1]}}]}}}
                for commit, signer, uri in [self.attested[digest], *self.also.get(digest, [])]]), ""
        path = args[1]
        if path.endswith("?recursive=1"):
            files = self.files.get(path.split("/trees/")[1].split("?")[0])
            if files is None:
                return 1, "", "not found"
            return 0, json.dumps({"truncated": self.truncated, "tree": [
                {"path": f, "type": "blob", "mode": "100644", "sha": sha} for f, sha in files.items()]}), ""
        if path in (f"repos/{REPO}/git/trees/{TREE}", f"repos/{REPO}/git/trees/{OTHER_TREE}"):
            tree = path.rsplit("/", 1)[1]
            return 0, json.dumps({"tree": [{"path": "claude-code", "type": "tree", "sha": self.addon_dir.get(tree, "addon")}]}), ""
        if path in (f"repos/{REPO}/git/trees/addon", f"repos/{REPO}/git/trees/addon-base"):
            return 0, json.dumps({"tree": [{"path": "config.yaml", "type": "blob", "sha": "cfg" + path[-5:]}]}), ""
        if path in (f"repos/{REPO}/git/blobs/cfgaddon", f"repos/{REPO}/git/blobs/cfg-base"):
            config = self.tree_config if path.endswith("addon") else {**self.tree_config, "version": self.base_version, "image": IMAGE}
            content = base64.b64encode(yaml.safe_dump(config).encode()).decode()
            return 0, json.dumps({"content": content}), ""
        if path.startswith(f"repos/{REPO}/git/commits/"):
            commit = path.rsplit("/", 1)[1]
            return 0, json.dumps({"tree": {"sha": self.commit_tree[commit]}}), ""
        return 1, "", "not found"

    def run(self, argv):
        self.writes.append(argv)
        if argv[:4] == ["docker", "buildx", "imagetools", "create"]:
            tag = argv[5].rsplit(":", 1)[1]
            sources = [s.rsplit("@", 1)[1] for s in argv[6:]]
            if len(sources) == 1:
                self.tags[tag] = sources[0]
            else:
                # The shape imagetools writes (read from a real candidate join): one entry per
                # source image, carrying its media type, digest, size and platform.
                arch_of = {d: a for a, d in self.platform.items()}
                entries = []
                for d in sources:
                    os_name, architecture = addon_image.PLATFORMS[arch_of[d]].split("/")
                    entries.append({"mediaType": "application/vnd.docker.distribution.manifest.v2+json",
                                    "digest": d, "size": len(self.objects[d]),
                                    "platform": {"architecture": architecture, "os": os_name}})
                digest, body = _blob({"schemaVersion": 2, "mediaType": "application/vnd.oci.image.index.v1+json",
                                      "manifests": entries})
                self.objects[digest] = body
                self.tags[tag] = digest
            self.lag[tag] = self.lag_after_write
        if argv[:2] == ["docker", "push"]:
            tag = argv[2].rsplit(":", 1)[1]
            arch = tag.rsplit("-", 1)[1]
            self.tags[tag] = self.platform[arch]
        return 0


def promote(world, digest=None, env=MAIN, version=VERSION, tree=TREE):
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        return addon_image.promote(version, tree, digest or world.index, env, world.registry_for, world.gh, world.run)


print("Promotion publishes a proven candidate, once")
w = World()
check("a proven candidate is published", promote(w), 0)
check("with one copy of that digest", w.writes, [["docker", "buildx", "imagetools", "create", "--tag",
                                                  f"{IMAGE}:{VERSION}", f"{IMAGE}@{w.index}"]])
check("the version is that digest", w.tags.get(VERSION), w.index)
check("running it again is a no-op", (promote(w), len(w.writes)), (0, 1))

print("Promotion refuses, and writes nothing, when a fact is missing")


def refuses(label, world, **kwargs):
    before = world.tags.get(VERSION)
    code = promote(world, **kwargs)
    check(label, (code, world.writes, world.tags.get(VERSION)), (1, [], before))


w = World()
w.tags[VERSION] = w.platform["amd64"]
refuses("the version already names another digest", w)
w = World()
w.status[VERSION] = 503
refuses("the registry cannot say whether the version exists", w)
w = World()
w.status[VERSION] = 401
refuses("the registry denies the read", w)
w = World()
w.token_status = 500
refuses("the registry gives no token", w)
w = World()
del w.attested[w.index]
refuses("an unattested digest", w)
w = World()
del w.attested[w.platform["aarch64"]]
refuses("a platform image is unattested", w)
w = World()
w.attested[w.index] = (OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")
refuses("an attestation for another tree", w)
w = World()
w.attested[w.index] = (COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")
refuses("signed by a workflow from another commit", w)
w = World()
w.attested[w.index] = (COMMIT, COMMIT, "https://github.com/x/r")
refuses("attested from another repository", w)
w = World()
w.tags[f"{VERSION}-rc.{TREE}"] = w.platform["amd64"]
refuses("the tree's candidate is another digest", w)
w = World(arches=("amd64",))
refuses("a platform the tree declares is missing", w)
w = World(labelled="1.63.0")
refuses("images labelled with another version", w)
w = World(tree_version="1.63.0")
refuses("the tree is another version", w)
w = World()
refuses("an input tree that is not the full id", w, tree=TREE[:12])
w = World()
refuses("a digest that is not a sha256", w, digest="latest")
w = World()
w.tree_config["image"] = "evil.example/o/addon"
refuses("a tree whose image is outside this repository's namespace", w)
check("and nothing was asked of any registry", w.urls, [])
w = World()
check("not from main", (promote(w, env={**MAIN, "GITHUB_REF": "refs/heads/x"}), w.writes, w.gh_calls), (1, [], []))
w = World()
w.objects[w.index] = w.objects[w.index] + b" "
refuses("content that does not match its digest", w)

print("A digest several trees built is proven by any of them, never by the others alone")
w = World()
w.also[w.index] = [(OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")]
check("a digest attested from this tree's CI and another's is promoted", promote(w), 0)
w = World()
w.attested[w.index] = (OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")
w.also[w.index] = [(COMMIT, COMMIT, "https://github.com/x/r")]
refuses("one attestation from another repository still refuses the digest", w)

print("A proof carries over a tree-identical rebuild")
FILES = {".github/workflows/ci.yml": "1", "claude-code/config.yaml": "2", "claude-code/Dockerfile": "3",
         "claude-code/CHANGELOG.md": "4", "claude-code/DOCS.md": "5", "claude-code/README.md": "6",
         "claude-code/app/test/x.js": "7", "README.md": "8"}


def carried_world(**changes) -> "World":
    w = World()
    w.tags[f"{VERSION}-rc.{OTHER_TREE}"] = w.index
    w.also[w.index] = [(OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")]
    for digest in w.platform.values():
        w.also[digest] = [(OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")]
    w.files[TREE] = dict(FILES)
    w.files[OTHER_TREE] = {**FILES, **{k: v for k, v in changes.items() if v is not None}}
    for path, value in changes.items():
        if value is None:
            del w.files[OTHER_TREE][path]
    return w


def carry(world, version=VERSION, first=TREE, second=OTHER_TREE):
    try:
        return addon_image.carried(version, first, second, REPO, world.registry_for, world.gh)
    except addon_image.Refused as error:
        return f"refused: {error}"


w = carried_world(**{".github/workflows/ci.yml": "changed", "README.md": "changed", "claude-code/CHANGELOG.md": "changed",
                     "claude-code/DOCS.md": "changed", "claude-code/README.md": "changed", ".github/new.sh": "new"})
check("CI files, the repository's docs and the add-on's three documents may differ", carry(w), w.index)
check("and nothing was written to a registry", w.writes, [])
for label, changes in [
    ("the add-on's config", {"claude-code/config.yaml": "changed"}),
    ("a file the image is built from", {"claude-code/Dockerfile": "changed"}),
    ("a test inside the add-on directory (unclassified is not free)", {"claude-code/app/test/x.js": "changed"}),
    ("a file added to the add-on directory", {"claude-code/apparmor.txt": "new"}),
    ("a file removed from the add-on directory", {"claude-code/app/test/x.js": None}),
]:
    got = carry(carried_world(**changes))
    check(f"a difference in {label} does not carry", (got.startswith("refused:"), "outside the image" in got), (True, True))
check("the refusal names the file", "claude-code/config.yaml" in carry(carried_world(**{"claude-code/config.yaml": "x"})), True)

w = carried_world()
w.tags[f"{VERSION}-rc.{OTHER_TREE}"] = w.platform["amd64"]
check("candidates of different digests do not carry", carry(w).startswith("refused: the candidates differ"), True)
w = carried_world()
del w.tags[f"{VERSION}-rc.{OTHER_TREE}"]
check("a tree that published no candidate does not carry", carry(w).startswith("refused:"), True)
w = carried_world()
del w.also[w.index]
check("an earlier tree's attestation alone never carries", carry(w).startswith("refused:") and "not attested as built from tree" in carry(w), True)
w = carried_world()
del w.also[w.platform["aarch64"]]
check("nor does a platform image only the earlier tree built", carry(w).startswith("refused:"), True)
w = carried_world()
w.also[w.index] = [(OTHER_COMMIT, OTHER_COMMIT, "https://github.com/x/r")]
check("an attestation from another repository does not carry", carry(w).startswith("refused:"), True)
check("the same tree twice has nothing to carry", carry(carried_world(), first=TREE, second=TREE).startswith("refused:"), True)
check("a short tree id is refused", carry(carried_world(), second=OTHER_TREE[:12]).startswith("refused:"), True)
check("another version is refused", carry(carried_world(), version="1.63.0").startswith("refused:"), True)
w = carried_world()
w.truncated = True
check("a listing GitHub cut short does not carry", "incomplete" in carry(w), True)
w = carried_world()
del w.files[OTHER_TREE]
check("a tree that cannot be listed does not carry", carry(w).startswith("refused:"), True)
w = carried_world()
w.status[f"{VERSION}-rc.{TREE}"] = 503
check("a registry that cannot answer does not carry", carry(w).startswith("refused:"), True)

print("A build is compared with earlier candidates of the same add-on directory")


def report(world, tree=OTHER_TREE) -> str:
    return "\n".join(addon_image.reproducibility(VERSION, tree, REPO, world.registry_for(IMAGE), world.gh))


w = carried_world()
text = report(w)
check("the same add-on directory and the same digest is reproducible", ("- reproducible: tree " + TREE[:12] in text, "NOT" in text), (True, False))
w = carried_world()
w.tags[f"{VERSION}-rc.{OTHER_TREE}"] = w.platform["amd64"]
check("the same add-on directory with another digest is reported as not reproducible",
      ("**NOT reproducible**: tree " + TREE[:12] in report(w)), True)
w = carried_world()
w.addon_dir[OTHER_TREE] = "different"
w.tags[f"{VERSION}-rc.{OTHER_TREE}"] = w.platform["amd64"]
text = report(w)
check("another add-on directory is not compared, however the digests differ", ("NOT" in text, "nothing to compare" in text), (False, True))
w = carried_world()
w.tags[f"{VERSION}-rc.{TREE}-amd64"] = w.platform["amd64"]
w.tags[f"1.63.0-rc.{'e' * 40}"] = w.platform["amd64"]
check("per-architecture tags and other versions are not candidates to compare with",
      report(w).count("- reproducible:"), 1)
w = carried_world()
w.status[f"{VERSION}-rc.{TREE}"] = 503
check("an earlier candidate that cannot be read is said so, not skipped", "could not be compared" in report(w), True)
w = World()
check("a first candidate has nothing to compare", "nothing to compare" in report(w, TREE), True)
w = carried_world()
w.token_status = 500
try:
    report(w)
    check("an unreadable registry raises (the command reports it and still exits 0)", "returned", "raised")
except addon_image.Refused:
    check("an unreadable registry raises (the command reports it and still exits 0)", "raised", "raised")

print("Credentials go only to this repository's own namespace")
creds = {"ACTOR": "a", "TOKEN": "t", "GITHUB_REPOSITORY": "Owner/r"}
check("its own image", addon_image.registry_auth(creds, "ghcr.io/owner/addon"), ("a", "t"))
check("another owner's image", addon_image.registry_auth(creds, "ghcr.io/other/addon"), None)
check("another registry", addon_image.registry_auth(creds, "evil.example/owner/addon"), None)
check("a look-alike host", addon_image.registry_auth(creds, "ghcr.io.evil.example/owner/addon"), None)

print("Writes go only to the role's own tags")


def guarded(label, ref, role, tree=TREE, want="refused"):
    try:
        addon_image.guard(ref, role, VERSION, tree)
        got = "allowed"
    except SystemExit:
        got = "refused"
    check(label, got, want)


guarded("a candidate tag", f"{IMAGE}:{VERSION}-rc.{TREE}-amd64", "candidate", want="allowed")
guarded("a candidate manifest", f"{IMAGE}:{VERSION}-rc.{TREE}", "candidate", want="allowed")
guarded("a candidate never writes the version", f"{IMAGE}:{VERSION}", "candidate")
guarded("a candidate never writes latest", f"{IMAGE}:latest", "candidate")
guarded("a candidate never writes another tree", f"{IMAGE}:{VERSION}-rc.{OTHER_TREE}", "candidate")
guarded("a candidate never writes a short tree", f"{IMAGE}:{VERSION}-rc.{TREE[:12]}", "candidate")
guarded("a candidate never writes another version", f"{IMAGE}:1.65.0-rc.{TREE}", "candidate")
guarded("a release writes its version", f"{IMAGE}:{VERSION}", "release", want="allowed")
guarded("a release never writes a candidate", f"{IMAGE}:{VERSION}-rc.{TREE}", "release")
guarded("a release never writes another version", f"{IMAGE}:1.65.0", "release")


def quietly(fn, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = fn(*args)
    return code, out.getvalue()


print("A candidate is pushed once and never replaced")
w = World()
del w.tags[f"{VERSION}-rc.{TREE}"]
registry = w.registry_for(IMAGE)
code, out = quietly(addon_image.push_candidate, registry, VERSION, TREE, "amd64", w.run)
check("an absent architecture is pushed", (code, w.writes), (0, [["docker", "push", f"{IMAGE}:{VERSION}-rc.{TREE}-amd64"]]))
check("and its platform digest is reported", out.strip(), f"digest={w.platform['amd64']}")
check("an existing one is not pushed again",
      (quietly(addon_image.push_candidate, registry, VERSION, TREE, "amd64", w.run)[0], len(w.writes)), (1, 1))
w.status[f"{VERSION}-rc.{TREE}-aarch64"] = 500
check("an unknown state is not pushed over",
      (quietly(addon_image.push_candidate, registry, VERSION, TREE, "aarch64", w.run)[0], len(w.writes)), (1, 1))
del w.status[f"{VERSION}-rc.{TREE}-aarch64"]
quietly(addon_image.push_candidate, registry, VERSION, TREE, "aarch64", w.run)
code, out = quietly(addon_image.join_candidate, registry, VERSION, TREE, ["amd64", "aarch64"], w.run)
check("the architectures are joined by digest", (code, w.writes[-1][6:]),
      (0, [f"{IMAGE}@{w.platform['amd64']}", f"{IMAGE}@{w.platform['aarch64']}"]))
check("a joined manifest is new", "created=true" in out, True)
check("a manifest this run joined is attested", "attest=true" in out, True)
joined = w.tags[f"{VERSION}-rc.{TREE}"]
code, out = quietly(addon_image.join_candidate, registry, VERSION, TREE, ["amd64", "aarch64"], w.run)
check("an existing manifest is kept: nothing is written again", (code, "created=false" in out, len(w.writes)), (0, True, 3))
check("a re-run that finds this tree's own join attests it", (f"digest={joined}" in out, "attest=true" in out), (True, True))


def join_world(lag=0):
    world = World()
    del world.tags[f"{VERSION}-rc.{TREE}"]
    for arch in ("amd64", "aarch64"):
        world.tags[f"{VERSION}-rc.{TREE}-{arch}"] = world.platform[arch]
    world.lag_after_write = lag
    return world


def join(world, waits=None):
    sleep = (waits.append if waits is not None else (lambda seconds: None))
    return quietly(addon_image.join_candidate, world.registry_for(IMAGE), VERSION, TREE,
                   ["amd64", "aarch64"], world.run, sleep)


print("A join the registry does not show yet is read again, for a bounded time")
w = join_world(lag=2)
waits = []
code, out = join(w, waits)
check("a join that reads as absent at first is found when read again",
      (code, "created=true" in out, "attest=true" in out, len(waits)), (0, True, True, 2))
w = join_world(lag=1000)
waits = []
code, out = join(w, waits)
check("a join that never shows fails, and says nothing to attest", (code, "attest=true" in out), (1, False))
check("and the wait for it is bounded", 0 < sum(waits) <= 60, True)

print("Only this tree's own join is attested by a run that did not write it")


def foreign(world, index):
    digest, body = _blob(index)
    world.objects[digest] = body
    world.tags[f"{VERSION}-rc.{TREE}"] = digest
    return digest


def entry(world, arch):
    os_name, architecture = addon_image.PLATFORMS[arch].split("/")
    return {"mediaType": "application/vnd.oci.image.manifest.v1+json", "digest": world.platform[arch],
            "size": 1, "platform": {"os": os_name, "architecture": architecture}}


INDEX = "application/vnd.oci.image.index.v1+json"
w = join_world()
foreign(w, {"schemaVersion": 2, "mediaType": INDEX, "manifests": [entry(w, "aarch64"), entry(w, "amd64")]})
code, out = join(w)
check("the shape imagetools writes, children in any order, is this tree's join",
      (code, "attest=true" in out, len(w.writes)), (0, True, 0))
for label, index in [
    ("a manifest missing an architecture", lambda w: {"schemaVersion": 2, "mediaType": INDEX,
                                                      "manifests": [entry(w, "amd64")]}),
    ("a manifest with an image this tree did not push",
     lambda w: {"schemaVersion": 2, "mediaType": INDEX,
                "manifests": [entry(w, "amd64"), {**entry(w, "aarch64"), "digest": "sha256:" + "f" * 64}]}),
    ("a manifest with an extra entry", lambda w: {"schemaVersion": 2, "mediaType": INDEX,
                                                  "manifests": [entry(w, "amd64"), entry(w, "aarch64"),
                                                                entry(w, "amd64")]}),
    ("a manifest that carries more than the join", lambda w: {"schemaVersion": 2, "mediaType": INDEX,
                                                             "annotations": {"x": "y"},
                                                             "manifests": [entry(w, "amd64"), entry(w, "aarch64")]}),
    ("an entry that carries more than the join", lambda w: {"schemaVersion": 2, "mediaType": INDEX,
                                                           "manifests": [entry(w, "amd64"),
                                                                         {**entry(w, "aarch64"), "urls": ["x"]}]}),
    ("a single image on the candidate tag", lambda w: {"mediaType": "application/vnd.oci.image.manifest.v1+json",
                                                       "config": {"digest": "sha256:" + "e" * 64}}),
]:
    w = join_world()
    foreign(w, index(w))
    code, out = join(w)
    check(f"{label} is refused, and nothing is attested or written",
          (code, "attest=true" in out, len(w.writes)), (1, False, 0))

ci = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
attest_steps = [step for job in ci["jobs"].values() for step in job.get("steps", [])
                if step.get("uses", "").startswith("actions/attest@") and "join" in str(step.get("with"))]
check("the joined manifest is attested whenever the script says attest",
      [step.get("if") for step in attest_steps], ["steps.join.outputs.attest == 'true'"])

print("A release pull request's image is its own proven candidate")


def release_pr(world):
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        return addon_image.release_pr(IMAGE, VERSION, TREE, MAIN, world.registry_for, world.gh, world.get)


w = World()
check("not yet promoted", release_pr(w), 1)
w.tags[VERSION] = w.index
check("promoted from this tree's candidate", release_pr(w), 0)
w = World()
w.tags[VERSION] = w.platform["amd64"]
check("published from something else", release_pr(w), 1)
w = World()
w.tags[VERSION] = w.index
w.status[VERSION] = 503
check("the registry cannot be asked", release_pr(w), 2)

print("A release pull request is ready when its candidate is proven")


def release_candidate(world, tree=TREE):
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        return addon_image.release_candidate(IMAGE, VERSION, tree, MAIN, world.registry_for, world.gh)


w = World()
check("a proven candidate is ready, with nothing promoted", release_candidate(w), 0)
check("the version tag is not asked for", any(u.endswith(f"/manifests/{VERSION}") for u in w.urls), False)
w = World()
del w.tags[f"{VERSION}-rc.{TREE}"]
check("a candidate that was not built", release_candidate(w), 1)
w = World()
w.tags[f"{VERSION}-rc.{TREE}"] = w.platform["amd64"]
check("a candidate that is a single image", release_candidate(w), 1)
w = World(labelled="1.0.0")
check("a candidate labelled for another version", release_candidate(w), 1)
w = World()
w.attested.pop(w.platform["aarch64"])
check("a platform image that is not attested", release_candidate(w), 1)
w = World()
w.status[f"{VERSION}-rc.{TREE}"] = 503
check("the registry cannot be asked", release_candidate(w), 2)

print("A platform candidate counts as published only when it is attested from this tree")


def candidate_state(world, arch="aarch64", tree=TREE):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = addon_image.candidate_state(IMAGE, VERSION, tree, arch, MAIN, world.registry_for(IMAGE), world.gh)
    return code, out.getvalue()


def with_platform_tags(world):
    for arch, digest in world.platform.items():
        world.tags[f"{VERSION}-rc.{TREE}-{arch}"] = digest
    return world


w = with_platform_tags(World())
check("an attested platform candidate exists", candidate_state(w), (0, "exists=true\n"))
w = World()
check("a platform candidate never pushed does not exist", candidate_state(w), (0, "exists=false\n"))
w = with_platform_tags(World())
del w.attested[w.platform["aarch64"]]
code, out = candidate_state(w)
check("a pushed platform candidate that was never attested is refused, not skipped", (code, "exists=true" in out), (1, False))
check("the refusal says the tree has to change", "never attested" in out and "change the tree" in out, True)
w = with_platform_tags(World())
w.attested[w.platform["aarch64"]] = (OTHER_COMMIT, OTHER_COMMIT, f"https://github.com/{REPO}")
check("a platform candidate attested only from another tree is refused", candidate_state(w)[0], 1)
w = with_platform_tags(World())
w.status[f"{VERSION}-rc.{TREE}-aarch64"] = 503
check("the registry cannot be asked", candidate_state(w)[0], 2)
w = with_platform_tags(World())
real_gh = w.gh
w.gh = lambda args: (1, "", "HTTP 502: Bad Gateway") if args[:2] == ["attestation", "verify"] else real_gh(args)
check("an attestation lookup that fails for another reason is not a verdict", candidate_state(w)[0], 2)
w = with_platform_tags(World())
real_gh = w.gh
w.gh = lambda args: (1, "", "Error: HTTP 404: Not Found") if args[:2] == ["attestation", "verify"] else real_gh(args)
check("the attestation API's 404 means unattested", candidate_state(w)[0], 1)

print("The merge gate lets a release land only once it is promoted")


def release_gate(world, base=OTHER_TREE, head=TREE, detect=False):
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        return addon_image.release_gate(base, head, MAIN, world.registry_for, world.gh, world.get, detect)


w = World()
w.addon_dir[OTHER_TREE] = "addon-base"
check("a release that is not promoted", release_gate(w), 1)
w.tags[VERSION] = w.index
check("a release promoted to the proven digest", release_gate(w), 0)
w.tags[VERSION] = w.platform["amd64"]
check("a release promoted to another digest", release_gate(w), 1)
w.urls.clear()
check("a release is detected without asking the registry", (release_gate(w, detect=True), w.urls), (3, []))
w = World()
check("a pull request that offers no new version", (release_gate(w), release_gate(w, detect=True)), (0, 0))
w = World(tree_version="1.63.4")
w.base_version = "1.63.4"
w.addon_dir[OTHER_TREE] = "addon-base"
w.tree_config["image"] = "ghcr.io/o/other"
check("a changed image under the same version is gated", release_gate(w, detect=True), 3)
w = World()
w.addon_dir[OTHER_TREE] = "addon-base"
w.status[VERSION] = 503
check("a registry that cannot be asked", release_gate(w), 2)
w = World()
w.addon_dir[OTHER_TREE] = "addon-base"
check("a base that cannot be read", release_gate(w, base="1" * 40), 2)
w = World()
w.addon_dir[OTHER_TREE] = "addon-base"
w.tree_config.pop("image")
check("a version with no image to promote", release_gate(w), 0)

print("No workflow writes an image tag except through this script")
for workflow in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
    text = workflow.read_text(encoding="utf-8")
    raw = [w for w in ("docker push", "imagetools create", "docker tag") if w in text]
    check(f"{workflow.name} has no raw registry write", raw, [])
promote_wf = yaml.safe_load((ROOT / ".github" / "workflows" / "promote-image.yml").read_text(encoding="utf-8"))
job = promote_wf["jobs"]["promote"]
check("promotion runs only from main", job.get("if"), "github.ref == 'refs/heads/main'")
check("one promotion per version at a time", promote_wf["concurrency"],
      {"group": "promote-image-${{ inputs.version }}", "cancel-in-progress": False})
check("its inputs", sorted(promote_wf[True]["workflow_dispatch"]["inputs"]), ["digest", "tree", "version"])

print("A command run for a registry write leaves stdout to the step's key=value lines")
# The steps pipe stdout into $GITHUB_OUTPUT, so the trace line and the child's own
# output (docker push progress) must go to stderr.
import subprocess  # noqa: E402

probe = subprocess.run(
    [sys.executable, "-c",
     "import sys; sys.path.insert(0, sys.argv[1]); import addon_image; "
     "sys.exit(addon_image._run(['echo', 'from-child']))",
     str(pathlib.Path(__file__).resolve().parent)],
    capture_output=True, text=True, check=False)
check("the helper's exit status is the command's", probe.returncode, 0)
check("nothing reaches stdout", probe.stdout, "")
check("the trace and the child's output reach stderr", ("+ echo from-child" in probe.stderr, "from-child\n" in probe.stderr), (True, True))

print("source date epoch")
check("the build clock is the UTC time the snapshot names",
      addon_image.source_date_epoch("FROM x\nARG DEBIAN_SNAPSHOT=20261119T000000Z\n"), 1795046400)
for label, text in [("no snapshot", "FROM x\n"), ("a snapshot declared twice", "ARG DEBIAN_SNAPSHOT=20261119T000000Z\nARG DEBIAN_SNAPSHOT=20261120T000000Z\n"),
                    ("a value that is not a timestamp", "ARG DEBIAN_SNAPSHOT=latest\n")]:
    try:
        addon_image.source_date_epoch(text)
        check(f"{label} is refused", "accepted", "refused")
    except ValueError:
        check(f"{label} is refused", "refused", "refused")
check("the real Dockerfile yields a clock", addon_image.source_date_epoch(addon_image.DOCKERFILE.read_text()) > 1_700_000_000, True)

print(f"\n{'FAILED' if fails else 'ok'} — {fails} failing check(s)")
sys.exit(1 if fails else 0)
