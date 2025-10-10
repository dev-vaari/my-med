#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from backend.parser import parsuj_dane_medyczne

# Test dla echokardiografii przezklatkowej
html_echo = '''
<html>
<body>
<div>
<p><strong>WYNIKI BADAŃ</strong></p>
<p>ECHOKARDIOGRAFIA PRZEZKLATKOWA TTE (2025-08-18 09:15:00)</p>
<p>Pomiar</p>
<p>LV</p>
<p>LVRWT 0,53</p>
<p>IVSd 1,2 cm</p>
<p>LVIDd 4,6 cm</p>
<p>LVIDs 2,4 cm</p>
<p>LVPWd 1,1 cm</p>
<p>Masa LVd (ASE) 193 g</p>
<p>Wskaźnik masy LVd (ASE) 95 g/m2</p>
<p>LVEDV (Auto EF BIP) 114,0 ml</p>
<p>LVESV (Auto EF BIP) 43,8 ml</p>
<p>LVEF (Auto EF BIP) 62 %</p>
<p>RV</p>
<p>RVIDd 2,6 cm</p>
<p>IVC wdech. 5,2 mm</p>
<p>IVC wydech. 15,3 mm</p>
<p>FAC p. komory 56 %</p>
<p>LA / LAA</p>
<p>Średn. l. przeds. 2,8 cm</p>
<p>Objętość lewego przedsionka 54 ml</p>
<p>Wskaźniki objętości l. przeds. 27 ml/m2</p>
<p>RA</p>
<p>RAA (d) 14,2 cm2</p>
<p>Zastawka mitralna</p>
<p>Prędkość E w zast. mitralnej 0,81 m/s</p>
<p>E / A zast. mitralnej 1,14</p>
<p>Czas decel. w zast. mitralnej 103 ms</p>
<p>E' przegr. MV 12,3 cm/s</p>
<p>E / E' w przegr. cz. zast. mitralnej 6,6</p>
<p>E' w bocz. cz. zast. mitralnej 15,8 cm/s</p>
<p>Śred. E / E' w zast. mitralnej 5,7</p>
<p>AV</p>
<p>Vmaks w zast. aortalnej 1,13 m/s</p>
<p>Maks. gradient ciśn. w zast. aortalnej 5,08 mmHg</p>
<p>Aorta</p>
<p>Śred. pnia aorty 3,3 cm</p>
<p>Zastawka trójdzielna</p>
<p>TAPSE 1,8 cm</p>
<p>Vmaks fali niedomyk. zast. trójdzielnej 3,07 m/s</p>
<p>Maks. gradient ciś. fali niedomyk. zast. trójdzielnej 37,7 mmHg</p>
<p>Odkształcenie</p>
<p>GLPS śred. (AFI) -19,3 %</p>
<p>Zastawka mitralna</p>
<p>prawidłowa. Fala zwrotna +.</p>
<p>Zastawka aortalna</p>
<p>prawidłowa. Fala zwrotna nieobecna.</p>
<p>Zastawka trójdzielna</p>
<p>prawidłowa. Fala zwrotna +.</p>
<p>Zastawka pnia płucnego</p>
<p>prawidłowa. Śladowa fala zwrotna.</p>
<p>Osierdzie</p>
<p>bez płynu.</p>
<p>Lewa komora</p>
<p>Odcinkowa funkcja skurcz.:</p>
<p>Kurczliwość ścian: kurczliwość wszystkich segmentów prawidłowa.</p>
<p>Podsumowanie</p>
<p>Stan po HTx Kontrola po BEM . Lewa komora niepowiększona, bez regionalnych zaburzeń
                                 kurczliwości o prawidłowej frakcji wyrzutowej</p>
<p>Łagodna niedomykalnośc mitralna i trojdzielna</p>
<p>Prawa komora niepowiększona o prawidłowej funkcji skurczowej.</p>
<p>Pośrednie prawdopodobieństwo nadciśnienia płucnego.</p>
</div>
</body>
</html>
'''

if __name__ == "__main__":
    print("=== DEBIG HTML ===")
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html_echo, 'html.parser')
    print("Wszystkie elementy:")
    for elem in soup.find_all(['p', 'div', 'h1', 'h2', 'h3', 'strong']):
        text = elem.get_text(strip=True)
        if text:
            print(f"- {elem.name}: {text}")
    
    wynik = parsuj_dane_medyczne(html_echo)
    
    print("\n=== WYNIKI ANALIZY ===")
    print("Klucze w wyniku:", list(wynik.keys()))
    
    if 'wyniki_do_analizy' in wynik:
        print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
    if 'opisy_procedur' in wynik:
        print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
    if 'sekcje_tekstowe' in wynik:
        print(f"Ilość sekcji tekstowych: {len(wynik['sekcje_tekstowe'])}")
    
    print("\n=== PROCEDURY DIAGNOSTYCZNE ===")
    if 'opisy_procedur' in wynik:
        for nazwa, opis in wynik['opisy_procedur'].items():
            print(f"\n{nazwa}:")
            print(f"{opis[:200]}...")
    
    print("\n=== PARAMETRY LABORATORYJNE ===")
    if 'wyniki_do_analizy' in wynik:
        for param in wynik['wyniki_do_analizy']:
            print(f"{param['parametr']}: {param['wynik']}")
    
    print("\n=== SEKCJE TEKSTOWE ===")
    if 'sekcje_tekstowe' in wynik:
        for nazwa, tekst in wynik['sekcje_tekstowe'].items():
            print(f"\n{nazwa}:")
            print(f"{tekst[:200]}...")