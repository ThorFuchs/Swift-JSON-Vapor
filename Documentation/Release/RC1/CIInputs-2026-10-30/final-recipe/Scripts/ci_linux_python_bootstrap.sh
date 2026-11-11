#!/usr/bin/env bash
# Run only inside the reviewed, pinned Linux x86_64 container.
set -euo pipefail
evidence_dir=".qualification/V1/CI-BOOTSTRAP"
inputs_dir="$(pwd)/Scripts/CIInputs/linux-x86_64-ubuntu-20261030"
mkdir -p "$evidence_dir"
exec > "$evidence_dir/bootstrap.log" 2>&1

test "$(dpkg --print-architecture)" = amd64
temp_dir="$(mktemp -d)"
trap 'rm -rf "$temp_dir"' EXIT
cp "$inputs_dir/ubuntu.sources" "$evidence_dir/ubuntu.sources.txt"
mkdir -p "$temp_dir/archives/partial"
# This historical, signed snapshot has expired freshness metadata. Its three
# signed InRelease files and the complete downloaded package set are checked
# against fixed hashes below; APT's signature verification remains enabled.
rm -rf /var/lib/apt/lists/*
apt_options=(-o "Dir::Etc::sourcelist=$inputs_dir/ubuntu.sources"
  -o Dir::Etc::sourceparts=- -o Acquire::Check-Valid-Until=false
  -o APT::Update::Error-Mode=any -o "Dir::Cache::archives=$temp_dir/archives")
apt-get "${apt_options[@]}" update
sha256sum /var/lib/apt/lists/*InRelease > "$evidence_dir/signed-indexes.sha256"
cmp "$inputs_dir/signed-indexes.sha256" "$evidence_dir/signed-indexes.sha256"
cp "$evidence_dir/signed-indexes.sha256" "$evidence_dir/signed-indexes.sha256.txt"
packages=(python3=3.12.3-0ubuntu2.1 python3-minimal=3.12.3-0ubuntu2.1
  libpython3-stdlib=3.12.3-0ubuntu2.1 python3.12=3.12.3-1ubuntu0.17
  python3.12-minimal=3.12.3-1ubuntu0.17)
DEBIAN_FRONTEND=noninteractive apt-get "${apt_options[@]}" install -y --no-install-recommends --download-only "${packages[@]}"
(cd "$temp_dir/archives" && sha256sum ./*.deb | LC_ALL=C sort) > "$evidence_dir/packages.sha256"
cmp "$inputs_dir/packages.sha256" "$evidence_dir/packages.sha256"
cp "$evidence_dir/packages.sha256" "$evidence_dir/packages.sha256.txt"
DEBIAN_FRONTEND=noninteractive apt-get "${apt_options[@]}" install -y --no-install-recommends --no-download "${packages[@]}"
sha256sum /usr/bin/python3.12 > "$evidence_dir/python-binary.sha256"
cmp "$inputs_dir/python.sha256" "$evidence_dir/python-binary.sha256"
cp "$evidence_dir/python-binary.sha256" "$evidence_dir/python-binary.sha256.txt"
python3 --version
dpkg-query -W -f='${binary:Package}\t${Version}\t${Architecture}\n' | LC_ALL=C sort > "$evidence_dir/installed-packages.txt"
