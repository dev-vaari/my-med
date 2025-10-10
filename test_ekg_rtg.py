#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test dla EKG i RTG - problem z błędnym łączeniem
html_ekg_rtg = '''
<html>
<body>
<div>
<p><strong>WYNIKI BADAŃ</strong></p>

<p>EKG 12-ODPROWADZEŃ (2025-08-18 11:47:00)</p>
<p>Rytm zatokowy, miarowy, 93/min, oś serca pośrednia, niepełny blok prawej odnogi pęczka Hisa (QRS 110 ms).</p>

<p>RTG KLATKI PIERSIOWEJ P-A</p>
<p>Skierowanie na badanie RTG klatki piersiowej.</p>

<p>RTG KLATKI PIERSIOWEJ P-A (kod 87.440, data wykonania: 18.08.2025)</p>
<p>Serce nie powiększone</p>
<p>Płuca bez zmian zapalnych</p>
<p>Klatka piersiowa bez patologii</p>
</div>
</body>
</html>
'''

if __name__ == "__main__":
    wynik = parsuj_dane_medyczne(html_ekg_rtg)
    
    print("=== WYNIKI ANALIZY ===")
    print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
    print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
    print(f"Ilość sekcji tekstowych: {len(wynik['sekcje_tekstowe'])}")
    
    print("\n=== PROCEDURY DIAGNOSTYCZNE ===")
    for i, (nazwa, opis) in enumerate(wynik['opisy_procedur'].items(), 1):
        print(f"\n{i}. {nazwa}:")
        print(f"Długość opisu: {len(opis)} znaków")
        print(f"Opis: {opis}")
        print("-" * 60)