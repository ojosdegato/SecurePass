#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../dist"
key=${1:?Indica la huella de la clave autorizada}
sha256sum -c SHA256SUMS
for file in securepass_2.0.0-1_all.deb SHA256SUMS; do
    gpg --local-user "$key" --armor --detach-sign "$file"
    gpg --verify "$file.asc" "$file"
done
