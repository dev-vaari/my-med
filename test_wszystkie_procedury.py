#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test dla wszystkich procedur
html_wszystkie = '''
<html>
<body>
<div>
<p><strong>WYNIKI BADAŃ</strong></p>

<p>BIOPSJA SERCA (kod 37.25, data wykonania: 18.08.2025 09:20)</p>
<p>Dostęp: naczyniowy przezskórny prawostronny</p>
<p>Bioptaty pobrane z prawej komory</p>
<p>Komplikacje: brak</p>

<p>ELEKTROKARDIOGRAFIA Z 12 LUB WIĘCEJ ODPROWADZENIAMI (kod 89.522, data wykonania: 18.08.2025 11:47)</p>
<p>Rytm zatokowy miarowy</p>
<p>Blok prawej odnogi pęczka Hisa</p>
<p>Częstość: 75/min</p>

<p>ECHOKARDIOGRAFIA PRZEZKLATKOWA TTE (2025-08-18 09:15:00)</p>
<p>LVRWT 0,53</p>
<p>LVEF (Auto EF BIP) 62 %</p>
<p>TAPSE 1,8 cm</p>

<p>RTG KLATKI PIERSIOWEJ P-A (kod 87.440, data wykonania: 18.08.2025)</p>
<p>Serce nie powiększone</p>
<p>Płuca bez zmian zapalnych</p>
</div>
</body>
</html>
'''

if __name__ == "__main__":
    wynik = parsuj_dane_medyczne(html_wszystkie)
    
    print("=== WYNIKI ANALIZY ===")
    print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
    print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
    print(f"Ilość sekcji tekstowych: {len(wynik['sekcje_tekstowe'])}")
    
    print("\n=== PROCEDURY DIAGNOSTYCZNE ===")
    for nazwa, opis in wynik['opisy_procedur'].items():
        print(f"\n{nazwa}:")
        print(f"Długość opisu: {len(opis)} znaków")
        if len(opis) > 0:
            print(f"{opis}")
        else:
            print("PUSTY OPIS!")
        print("-" * 50)