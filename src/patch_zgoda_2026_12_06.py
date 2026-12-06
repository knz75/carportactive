"""Jednorazowo na serwerze: dopisuje do layout.py (src/ i pseo/) skrypt zgody na Google Analytics i link "Ustawienia cookies" w stopce."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A_OLD = '''<link rel="stylesheet" href="\'\'\' + ver("/css/kulman.css") + \'\'\'">\'\'\''''
A_NEW = '''<link rel="stylesheet" href="\'\'\' + ver("/css/kulman.css") + \'\'\'">
<script src="\'\'\' + ver("/js/zgoda.js") + \'\'\'" defer></script>\'\'\''''
B_OLD = '<a href="mailto:{EMAIL}">{EMAIL}</a></p>\n  </nav>'
B_NEW = '<a href="mailto:{EMAIL}">{EMAIL}</a> - <a href="#cookies" data-cookies>Ustawienia cookies</a></p>\n  </nav>'
for rel in ("src/layout.py", "pseo/layout.py"):
    p = os.path.join(ROOT, rel); s = open(p, encoding="utf-8").read()
    if "zgoda.js" in s:
        print(rel, "- już jest"); continue
    if s.count(A_OLD) != 1 or s.count(B_OLD) != 1:
        raise SystemExit(rel + " - NIE ZNALAZŁEM miejsca, nic nie zmieniam")
    open(p, "w", encoding="utf-8").write(s.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW))
    print(rel, "- ok")
