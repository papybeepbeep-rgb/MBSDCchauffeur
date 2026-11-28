#!/usr/bin/env python3
"""Mise à jour des clients de MBSDC Chauffeur à partir de Listing_horaires_clients.xlsx.

Usage :
  python3 maj_clients.py FICHIER.xlsx index.html [--traductions trad.json] [--ecrire]

- Compare l'Excel avec la liste D de index.html et affiche les changements.
- Les traductions (en, nl, ro, ar) déjà présentes sont réutilisées.
- Les textes nouveaux (stationnement "p" ou consignes "a") sans traduction sont listés :
  les ajouter dans trad.json sous la forme {"texte en français": {"en":..,"nl":..,"ro":..,"ar":..}}.
- Avec --ecrire (et seulement s'il y a des changements et aucune traduction manquante),
  réécrit index.html : liste D, nombre de clients, date, numéro de version 1.JJMMAAAA (NNNN).
"""
import json, re, sys, datetime, argparse
import openpyxl

# Corrections décidées par l'utilisateur, appliquées par-dessus l'Excel.
CORRECTIONS = {
    ("De Bree", "Maldegem"): {"g": [51.19581, 3.464489]},
    ("Aim Recycling", "Ostende"): {"a": lambda a: a.replace("derniere bascale", "Dernière bascule")},
}
# Textes qui ne se traduisent pas (numéros, e-mails…)
SANS_TRAD = re.compile(r"^[\d\s+./-]+$|@")


def lire_excel(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    entetes = [str(c.value).strip() if c.value else "" for c in ws[1]]
    attendu = ['Client', 'Ville', 'Ouverture lun-jeu', 'Fermeture lun-jeu', 'Ouverture vendredi',
               'Fermeture vendredi', 'Toilettes', 'Café', 'Douche', 'Stationnement', 'Consignes',
               'Latitude', 'Longitude', 'Coordonnées GPS', 'Adresse', 'Statut']
    if entetes[:16] != attendu:
        sys.exit("ERREUR colonnes inattendues : %r" % entetes)
    s = lambda v: "" if v is None else str(v).strip()
    yn = lambda v: s(v).lower() == "oui"
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        if s(r[15]) and s(r[15]).upper() != "OK":
            continue  # statut autre que OK : non publié
        o, f, vo, vf = s(r[2]), s(r[3]), s(r[4]), s(r[5])
        if vo == o and vf == f:
            vo = vf = ""
        x = {"a": s(r[10]), "g": [r[11], r[12]] if r[11] is not None else None,
             "n": s(r[0]), "l": s(r[1]), "o": o, "f": f,
             "t": yn(r[6]), "d": yn(r[8]), "c": yn(r[7]), "p": s(r[9]),
             "vo": vo, "vf": vf, "ad": s(r[14])}
        for k, v in CORRECTIONS.get((x["n"], x["l"]), {}).items():
            x[k] = v(x[k]) if callable(v) else v
        out.append(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx"); ap.add_argument("html")
    ap.add_argument("--traductions"); ap.add_argument("--ecrire", action="store_true")
    a = ap.parse_args()
    html = open(a.html, encoding="utf-8").read()
    m = re.search(r"const D=(\[.*?\]);\nconst D2", html, re.S)
    D = json.loads(m.group(1))
    N = lire_excel(a.xlsx)

    trad = {}
    for x in D:
        if "pt" in x: trad[x["p"].lower()] = x["pt"]
        if "at" in x: trad[x["a"].lower()] = x["at"]
    if a.traductions:
        trad.update({k.lower(): v for k, v in json.load(open(a.traductions, encoding="utf-8")).items()})

    manquantes, res = [], []
    for x in N:
        y = {k: x[k] for k in ["a", "g", "n", "l", "o", "f", "t", "d", "c", "p", "vo", "vf"]}
        for champ, cle in (("p", "pt"), ("a", "at")):
            if x[champ] and not SANS_TRAD.search(x[champ]):
                if x[champ].lower() in trad: y[cle] = trad[x[champ].lower()]
                else: manquantes.append(x[champ])
        y["ad"] = x["ad"]; res.append(y)

    cle = lambda x: (x["n"], x["l"])
    ancien = {cle(x): x for x in D}; nouveau = {cle(x): x for x in res}
    champs = ["a", "g", "o", "f", "t", "d", "c", "p", "vo", "vf", "ad"]
    changements = {
        "ajoutes": [k for k in nouveau if k not in ancien],
        "supprimes": [k for k in ancien if k not in nouveau],
        "modifies": {"%s (%s)" % k: {c: [ancien[k][c], nouveau[k][c]] for c in champs if ancien[k][c] != nouveau[k][c]}
                     for k in nouveau if k in ancien and any(ancien[k][c] != nouveau[k][c] for c in champs)},
        "nb_clients": len(res),
        "traductions_manquantes": sorted(set(manquantes)),
    }
    print(json.dumps(changements, ensure_ascii=False, indent=1, default=list))
    rien = not (changements["ajoutes"] or changements["supprimes"] or changements["modifies"])
    if rien:
        print("AUCUN CHANGEMENT"); return
    if not a.ecrire:
        return
    if manquantes:
        sys.exit("Traductions manquantes : rien n'a été écrit.")

    aujourdhui = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    d = aujourdhui.strftime("%d/%m/%Y"); dv = aujourdhui.strftime("%d%m%Y")
    html = html[:m.start(1)] + json.dumps(res, ensure_ascii=False, separators=(",", ":")) + html[m.end(1):]
    html, n1 = re.subn(r'(<small id="c-tileSub">)\d+( <span data-i="nClients">clients</span> · <span data-i="updOn">Mis à jour le</span> )\d\d/\d\d/\d{4}',
                       lambda mm: mm.group(1) + str(len(res)) + mm.group(2) + d, html)
    vm = re.search(r"1\.(\d{8}) \((\d{4})\)", html)
    num = int(vm.group(2)) + 1 if vm and vm.group(1) == dv else 1
    html, n2 = re.subn(r'1\.\d{8} \(\d{4}\)(<br><span data-i="ctUpdated"></span> )\d\d/\d\d/\d{4}',
                       lambda mm: "1.%s (%04d)" % (dv, num) + mm.group(1) + d, html)
    if n1 != 1 or n2 != 1:
        sys.exit("ERREUR : compteur ou version introuvable, rien n'a été écrit.")
    open(a.html, "w", encoding="utf-8").write(html)
    print("ECRIT : %d clients, version 1.%s (%04d)" % (len(res), dv, num))


if __name__ == "__main__":
    main()
