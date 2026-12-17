#!/bin/sh
# Erzeugt host.html aus index.html. Nach JEDER Änderung an index.html ausführen.
# Beide Dateien sind identisch bis auf die Seitenart (crew/host) und den Titel.
cd "$(dirname "$0")/.." || exit 1
sed -e 's/data-page="crew"/data-page="host"/' \
    -e 's#<title>Tripplanner</title>#<title>Tripplanner – Host</title>#' \
    index.html > host.html
echo "host.html neu erzeugt."
