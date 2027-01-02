#!/usr/bin/env python3
"""Testlauf für den Tripplanner.

Baut aus index.html zwei lokale Testseiten (ohne echtes Firebase, mit Nachbau der Datenbank)
und startet die Browser-Tests mit Playwright.

  pip install playwright && python -m playwright install chromium
  python tests/run.py            # alle Tests
  python tests/run.py t24 t31    # nur einzelne Tests

Gruppe a: Testseite ohne Owner-Kennzeichen (jede Anmeldung gilt als Owner).
Gruppe b: Testseite mit Owner-Kennzeichen für schmuel@example.com (Co-Hosts, Einladungslinks usw.).
"""
import os, re, sys, shutil, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HARN = os.path.join(HERE, 'harness')


def build(site, config):
    os.makedirs(site, exist_ok=True)
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    s = s.replace('https://unpkg.com/leaflet@1.9.4/dist/', '')
    if not os.environ.get('WITH_SW'):
        s = s.replace('<head>', '<head><script>window.NO_SW=1</script>', 1)
    # Testzugriff auf interne Variablen: window.X("ausdruck")
    i = s.rindex('\n}\n')
    s = s[:i] + '\nwindow.X=(f)=>eval(f);' + s[i:]
    open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(s)
    h = s.replace('data-page="crew"', 'data-page="host"', 1).replace('manifest-crew.webmanifest', 'manifest-host.webmanifest').replace('icons/crew-', 'icons/host-')
    open(os.path.join(site, 'host.html'), 'w', encoding='utf-8').write(h)
    for f in ('leaflet.js', 'leaflet.css'):
        shutil.copy(os.path.join(HARN, f), site)
    shutil.copy(os.path.join(HARN, config), os.path.join(site, 'firebase-config.js'))
    for extra in ('sw.js', 'manifest-crew.webmanifest', 'manifest-host.webmanifest'):
        if os.path.exists(os.path.join(ROOT, extra)):
            shutil.copy(os.path.join(ROOT, extra), site)
    if os.path.isdir(os.path.join(ROOT, 'icons')):
        shutil.copytree(os.path.join(ROOT, 'icons'), os.path.join(site, 'icons'), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(ROOT, 'geo')):
        shutil.copytree(os.path.join(ROOT, 'geo'), os.path.join(site, 'geo'), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(ROOT, 'flags')):
        shutil.copytree(os.path.join(ROOT, 'flags'), os.path.join(site, 'flags'), dirs_exist_ok=True)


def main():
    want = set(sys.argv[1:])
    tmp = tempfile.mkdtemp(prefix='nordwaerts-test-')
    out = os.path.join(HERE, 'out')
    os.makedirs(out, exist_ok=True)
    sites = {'a': os.path.join(tmp, 'a'), 'b': os.path.join(tmp, 'b')}
    build(sites['a'], 'config_a.js')
    build(sites['b'], 'config_b.js')
    results = []
    for grp in ('a', 'b'):
        files = sorted(f for f in os.listdir(os.path.join(HERE, grp)) if re.fullmatch(r't\d+\.py', f))
        for f in sorted(files, key=lambda x: int(x[1:-3])):
            name = f[:-3]
            if want and name not in want:
                continue
            env = dict(os.environ, SITE=sites[grp], OUT=out, PYTHONPATH=HARN)
            t0 = time.time()
            for attempt in (1, 2):  # einige Tests sind zeitkritisch: bei Fehler einmal wiederholen
                p = subprocess.run([sys.executable, os.path.join(HERE, grp, f)], cwd=HARN, env=env,
                                   capture_output=True, text=True, timeout=600)
                lines = [l for l in p.stdout.strip().splitlines() if l.strip()]
                ok = p.returncode == 0 and bool(lines) and lines[-1].rstrip().endswith('[]')
                if ok:
                    break
            results.append((name, ok, time.time() - t0))
            print(('OK    ' if ok else 'FEHLER') + f'  {name}  ({time.time() - t0:.0f} s)' + ('  (im 2. Versuch)' if ok and attempt == 2 else ''))
            if not ok:
                print('\n'.join(('    ' + l) for l in (p.stdout + p.stderr).strip().splitlines()[-15:]))
    bad = [n for n, ok, _ in results if not ok]
    print(f'\n{len(results) - len(bad)} von {len(results)} Tests ohne Fehler.' + (f' Fehlgeschlagen: {", ".join(bad)}' if bad else ''))
    print('Bildschirmfotos der Tests liegen in tests/out/.')
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
