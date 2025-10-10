#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test dla dużego pliku HTML z wieloma procedurami
def test_duzy_plik():
    try:
        with open('/home/vaari/.htmls/26.11.2024.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        print(f"Rozmiar pliku: {len(html_content)} znaków")
        
        wynik = parsuj_dane_medyczne(html_content)
        
        print("=== WYNIKI ANALIZY DUŻEGO PLIKU ===")
        print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
        print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
        print(f"Ilość sekcji tekstowych: {len(wynik['sekcje_tekstowe'])}")
        
        print("\n=== PROCEDURY DIAGNOSTYCZNE ===")
        for i, (nazwa, opis) in enumerate(wynik['opisy_procedur'].items(), 1):
            print(f"\n{i}. {nazwa}:")
            print(f"Długość opisu: {len(opis)} znaków")
            # Pokaż tylko początek opisu dla czytelności
            preview = opis[:200].replace('\n', ' ')
            print(f"Początek: {preview}...")
            
        print("\n=== PARAMETRY LABORATORYJNE (pierwsze 10) ===")
        for i, param in enumerate(wynik['wyniki_do_analizy'][:10], 1):
            print(f"{i}. {param['parametr']}: {param['wynik']} - OCENA: {param['ocena']}")
            if param['norma']:
                print(f"   Norma: {param['norma']['min']}-{param['norma']['max']} {param['norma']['jednostka']}")
            print(f"   ({param['data']}) - {param['badanie']}")
            
        # === NOWE: STATYSTYKI NORM ===
        if 'statystyki_norm' in wynik:
            stats = wynik['statystyki_norm']
            print(f"\n=== STATYSTYKI NORM MEDYCZNYCH ===")
            print(f"Łącznie parametrów: {stats['total']}")
            print(f"Za niskie: {stats['za_niskie']}")
            print(f"W normie: {stats['norma']}")
            print(f"Za wysokie: {stats['za_wysokie']}")
            print(f"Brak norm: {stats['nie_określono']}")
            print(f"Procent nieprawidłowych: {stats['procent_nieprawidlowe']}%")
            
        print("\n=== SEKCJE TEKSTOWE ===")
        for nazwa, tekst in wynik['sekcje_tekstowe'].items():
            print(f"- {nazwa}: {len(tekst)} znaków")
            
    except Exception as e:
        print(f"BŁĄD: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_duzy_plik()