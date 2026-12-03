#!/usr/bin/env python3
"""Met à jour la date et le numéro de version de MBSDC Chauffeur avant chaque envoi sur GitHub.

Usage : python3 maj_date.py index.html [autre_copie.html ...]

- « Mis à jour le JJ/MM/AAAA » (page Clients) et la date de la fenêtre Contact → date du jour (heure de Bruxelles).
- Version 1.JJMMAAAA (NNNN) : NNNN repart à 0001 chaque nouveau jour, sinon +1.
Toutes les copies passées reçoivent la même date et la même version.
"""
import re, sys, datetime
from zoneinfo import ZoneInfo

now = datetime.datetime.now(ZoneInfo("Europe/Brussels"))
d, dv = now.strftime("%d/%m/%Y"), now.strftime("%d%m%Y")

pages = {f: open(f, encoding="utf-8").read() for f in sys.argv[1:]}
if not pages:
    sys.exit(__doc__)
nums = []
for f, h in pages.items():
    m = re.search(r"1\.(\d{8}) \((\d{4})\)", h)
    if not m:
        sys.exit("ERREUR : numéro de version introuvable dans " + f)
    nums.append(int(m.group(2)) if m.group(1) == dv else 0)
num = max(nums) + 1

for f, h in pages.items():
    h, n1 = re.subn(r'(<span data-i="updOn">Mis à jour le</span> )\d\d/\d\d/\d{4}', lambda m: m.group(1) + d, h)
    h, n2 = re.subn(r'1\.\d{8} \(\d{4}\)(<br><span data-i="ctUpdated"></span> )\d\d/\d\d/\d{4}',
                    lambda m: "1.%s (%04d)" % (dv, num) + m.group(1) + d, h)
    if n1 != 1 or n2 != 1:
        sys.exit("ERREUR : date introuvable dans %s, rien n'a été écrit." % f)
    pages[f] = h
for f, h in pages.items():
    open(f, "w", encoding="utf-8").write(h)
print("Date %s, version 1.%s (%04d)" % (d, dv, num))
