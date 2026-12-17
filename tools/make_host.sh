#!/bin/sh
# Erzeugt host.html aus index.html. Nach JEDER Änderung an index.html ausführen.
# Beide Dateien sind identisch bis auf Seitenart (crew/host), Titel und App-Beschreibung/Symbole.
cd "$(dirname "$0")/.." || exit 1
sed -e 's/data-page="crew"/data-page="host"/' \
    -e 's#<title>Tripplanner</title>#<title>Tripplanner – Host</title>#' \
    -e 's#manifest-crew.webmanifest#manifest-host.webmanifest#' \
    -e 's#icons/crew-#icons/host-#g' \
    -e 's#<meta name="apple-mobile-web-app-title" content="Tripplanner">#<meta name="apple-mobile-web-app-title" content="Trip Host">#' \
    index.html > host.html
echo "host.html neu erzeugt."
