#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test analizujący problem z RTG w dużym pliku
def test_rtg_problem():
    with open('/home/vaari/.htmls/26.11.2024.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    wynik = parsuj_dane_medyczne(html_content)
    
    print("=== ANALIZA PROBLEMÓW RTG ===")
    
    for nazwa, opis in wynik['opisy_procedur'].items():
        if 'RTG' in nazwa.upper():
            print(f"\nNazwa RTG: {nazwa}")
            print(f"Długość opisu: {len(opis)} znaków")
            
            # Sprawdź ile różnych dat RTG jest w opisie
            linie = opis.split('\n')
            daty_rtg = []
            for linia in linie:
                if 'RTG KLATKI PIERSIOWEJ' in linia and '2024-' in linia:
                    daty_rtg.append(linia.strip())
            
            print(f"Znalezione daty RTG w opisie: {len(daty_rtg)}")
            for data in daty_rtg:
                print(f"  - {data}")
            
            # Pokaż fragmenty opisu
            print(f"\nPoczątek opisu:")
            print(opis[:300])
            print("\n" + "="*50)
            print("Środek opisu:")
            srodek = len(opis) // 2
            print(opis[srodek:srodek+300])
            print("\n" + "="*50)
            print("Koniec opisu:")
            print(opis[-300:])if __name__ == "__main__":
    test_rtg_problem()