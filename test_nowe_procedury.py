#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test dla nowych procedur: GASTROSKOPIA, EKG (krótki), ECHOKARDIOGRAFIA (bez przezklatkowa)
html_nowe_procedury = '''
<html>
<body>
<div>
<p><strong>WYNIKI BADAŃ</strong></p>

<p>GASTROSKOPIA (2024-10-31 09:49:00)</p>
<p>Wyniki:</p>
<p>Endoskop wprowadzono pod kontrolą wzroku.</p>
<p>Przełyk w części górnej środkowej bez zmian. W części dolnej z dwoma linijnymi owrzodzeniami około 1,5 cm.</p>
<p>Dgn. Gastropatia krwotoczna - Forrest II b. Wrzody dolnej części przełyku i linii Z.</p>

<p>EKG (2024-10-31 14:14:00)</p>
<p>Rytm zatokowy miarowy 99/min., oś pośrednia, ujemne T w II, III, aVF, V4-V6, RBBB</p>

<p>ECHOKARDIOGRAFIA (2024-11-04 14:24:00)</p>
<p>W kontroli przyłóżkowej TTE po EMB niewielka ilość płynu w osierdziu podmostkowo do 10mm, podobnie w lewej przymostkowej modyfikowanej od LV, pozostałe projekcje słabo dostępne, w opłucnych płyn do 40-50mm.</p>

<p>GASTROSKOPIA (2024-11-22 12:05:00)</p>
<p>Wyniki:</p>
<p>Gastroskop wprowadzono do dwunastnicy, błona śluzowa dwunastnicy prawidłowa.</p>
<p>Żołądek o prawidłowych fałdach, błona śluzowa dna i trzonu prawidłowa, w antrum miernie zaczerwieniona.</p>
<p>Rozpoznanie: Stan po krwawieniu do gopp. Przepuklina rozworu przełykowego.</p>
</div>
</body>
</html>
'''

if __name__ == "__main__":
    wynik = parsuj_dane_medyczne(html_nowe_procedury)
    
    print("=== WYNIKI ANALIZY NOWYCH PROCEDUR ===")
    print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
    print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
    print(f"Ilość sekcji tekstowych: {len(wynik['sekcje_tekstowe'])}")
    
    print("\n=== PROCEDURY DIAGNOSTYCZNE ===")
    for i, (nazwa, opis) in enumerate(wynik['opisy_procedur'].items(), 1):
        print(f"\n{i}. {nazwa}:")
        print(f"Długość opisu: {len(opis)} znaków")
        print(f"Opis: {opis}")
        print("-" * 60)