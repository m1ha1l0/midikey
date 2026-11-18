#!/bin/sh
# Build midikey-<version>-offline.tar: the midikey .deb plus every package a stock
# Ubuntu 24.04 desktop is missing for it, so it installs with no internet.
#
# Packages come from Ubuntu's official archive (not this machine's extra repos),
# chosen against the official 24.04 desktop package list, so the bundle only ever
# adds packages and never replaces the target's own system packages.
#
# Needs internet while building. Never touches this machine's apt setup.
set -eu
cd "$(dirname "$0")"
ROOT=$PWD
VERSION=$(sed -n 's/^VERSION=//p' build-deb.sh)
DEB=midikey_${VERSION}_all.deb
OUT=midikey-${VERSION}-offline
MANIFEST_URL=https://releases.ubuntu.com/noble/ubuntu-24.04.3-desktop-amd64.manifest
ARCHIVE=http://archive.ubuntu.com/ubuntu

[ -f "$DEB" ] || ./build-deb.sh
WORK=$(mktemp -d)
[ -n "${KEEP:-}" ] && echo "Work folder: $WORK" || trap 'rm -rf "$WORK"' EXIT

# 1. Private apt that only knows Ubuntu's archive.
mkdir -p "$WORK/lists/partial" "$WORK/cache/archives/partial" "$WORK/etc/preferences.d" "$WORK/debs"
cat > "$WORK/sources.list" <<SOURCES
deb $ARCHIVE noble main restricted universe multiverse
deb $ARCHIVE noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu noble-security main restricted universe multiverse
SOURCES
: > "$WORK/status"
APT="-o Dir::Etc::SourceList=$WORK/sources.list -o Dir::Etc::SourceParts=/dev/null
     -o Dir::Etc::Preferences=/dev/null -o Dir::Etc::PreferencesParts=$WORK/etc/preferences.d
     -o Dir::State::Lists=$WORK/lists -o Dir::State::status=$WORK/status
     -o Dir::Cache=$WORK/cache -o Debug::NoLocking=1 -o APT::Architecture=amd64
     -o APT::Architectures::=amd64 -o APT::Architectures::=i386"
echo "Reading Ubuntu 24.04 package lists…"
apt-get $APT -qq update

# 2. Pretend to be a fresh Ubuntu 24.04 desktop.
curl -fsSL -A "midikey-build" -o "$WORK/manifest" "$MANIFEST_URL"
python3 - "$WORK/manifest" "$WORK/lists" "$WORK/status" <<'PY'
import glob, sys
manifest, lists, status = sys.argv[1:]
want = {}
for line in open(manifest):
    name, version = line.split()[:2]
    pkg, _, arch = name.partition(":")
    want[(pkg, arch or None)] = version
# One archive stanza per wanted package, for its fields. A name without ":arch"
# in the manifest is amd64 or arch-independent ("all"), never i386.
found = {}
for path in glob.glob(lists + "/*_Packages"):
    for stanza in open(path, encoding="utf-8", errors="replace").read().split("\n\n"):
        fields = dict(l.split(": ", 1) for l in stanza.splitlines() if ": " in l and not l.startswith(" "))
        pkg, arch = fields.get("Package"), fields.get("Architecture")
        key = (pkg, arch) if (pkg, arch) in want else (pkg, None) if arch in ("amd64", "all") else None
        if key in want and key not in found:
            found[key] = stanza
with open(status, "w") as out:
    for key, stanza in found.items():
        keep = [l for l in stanza.splitlines()
                # What each package is and provides; its own dependencies are left out,
                # since a real desktop already satisfies them.
                if l.split(":")[0] in ("Package", "Architecture", "Multi-Arch", "Provides", "Essential", "Priority")]
        # The exact version a fresh 24.04 desktop has, so apt adds Ubuntu's own
        # updates of base packages only where midikey's dependencies need them.
        out.write("\n".join(keep) + f"\nVersion: {want[key]}\nStatus: install ok installed\n\n")
print(f"Stock desktop: {len(found)} of {len(want)} packages matched")
PY

# 3. What would installing midikey's dependencies add?
DEPS=$(dpkg-deb -f "$DEB" Depends | sed 's/([^)]*)//g; s/,/ /g')
apt-get $APT -s -qq install $DEPS | awk '/^Inst /{print $2}' > "$WORK/missing"
echo "Missing on a stock desktop: $(wc -l < "$WORK/missing") packages"

# 4. Download them, add midikey, index the folder as a local apt repository.
( cd "$WORK/debs" && apt-get $APT -qq download $(cat "$WORK/missing") )
cp "$DEB" "$WORK/debs/"
( cd "$WORK/debs" && apt-ftparchive packages . > Packages 2>/dev/null )

# 5. Self-check: a fresh desktop whose ONLY source is this bundle must install midikey.
mkdir -p "$WORK/check/lists/partial" "$WORK/check/cache/archives/partial"
echo "deb [trusted=yes] file:$WORK/debs ./" > "$WORK/check/sources.list"
CHECK="-o Dir::Etc::SourceList=$WORK/check/sources.list -o Dir::Etc::SourceParts=/dev/null
       -o Dir::State::Lists=$WORK/check/lists -o Dir::State::status=$WORK/status
       -o Dir::Cache=$WORK/check/cache -o Debug::NoLocking=1 -o APT::Architecture=amd64"
apt-get $CHECK -qq update 2>/dev/null
if ! apt-get $CHECK -s -qq --no-remove install midikey > "$WORK/check/plan"; then
    echo "Self-check FAILED: the bundle is missing packages or would remove some" >&2; exit 1
fi
echo "Self-check passed on a fresh 24.04 desktop: $(grep -c '^Inst [^ ]* (' "$WORK/check/plan") new packages," \
     "$(grep -c '^Inst [^ ]* \[' "$WORK/check/plan") updated to Ubuntu's newer version, 0 removed"

cat > "$WORK/install.sh" <<'INSTALL'
#!/bin/sh
# Install midikey from this folder. No internet needed.
# Uses the folder as a temporary apt repository: apt adds what is missing, updates a
# base package to Ubuntu's own newer version only if midikey needs it, removes nothing.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/lists/partial"
echo "deb [trusted=yes] file:$HERE/debs ./" > "$TMP/sources.list"
APT="-o Dir::Etc::SourceList=$TMP/sources.list -o Dir::Etc::SourceParts=/dev/null -o Dir::State::Lists=$TMP/lists -o APT::Get::List-Cleanup=0"
sudo apt-get $APT update
sudo apt-get $APT install -y --no-remove midikey
echo
echo "midikey is installed. Open it from the app menu (Multimedia) or run: midikey"
INSTALL
chmod +x "$WORK/install.sh"

cat > "$WORK/README.txt" <<README
midikey $VERSION, offline installer for Ubuntu 24.04 (and systems based on it).

1. Copy this folder to the other computer (a USB stick works).
2. Open a terminal in this folder and run:  ./install.sh
3. Type your password when asked.

No internet needed. Only packages the computer is missing get installed.
Uninstall later with:  sudo apt remove midikey
README

rm -rf "$ROOT/$OUT" "$ROOT/$OUT.tar"
mkdir -p "$ROOT/$OUT"
cp -r "$WORK/debs" "$WORK/install.sh" "$WORK/README.txt" "$ROOT/$OUT/"
tar -cf "$ROOT/$OUT.tar" -C "$ROOT" "$OUT"
rm -rf "$ROOT/$OUT"
echo "Built $OUT.tar ($(du -h "$ROOT/$OUT.tar" | cut -f1))"
