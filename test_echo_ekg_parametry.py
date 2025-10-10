#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('/home/vaari/PythonVSC/WebMed/backend')

from parser import parsuj_dane_medyczne

# Test dla parametrów ECHO i EKG
html_echo_ekg = '''
<html>
<body>
<div>
<p><strong>WYNIKI BADAŃ</strong></p>

<p>ELEKTROKARDIOGRAFIA Z 12 LUB WIĘCEJ ODPROWADZENIAMI (kod 89.522, data wykonania: 18.08.2025 11:47)</p>
<p>Rytm zatokowy miarowy</p>
<p>Blok prawej odnogi pęczka Hisa</p>
<p>Częstość: 75/min</p>

<p>ECHOKARDIOGRAFIA PRZEZKLATKOWA TTE (2025-08-18 09:15:00)</p>
<p>LVRWT 0,53</p>
<p>LVEF (Auto EF BIP) 62 %</p>
<p>TAPSE 1,8 cm</p>

<table>
<tr><td>Parametr</td><td>Wynik</td><td>Norma</td></tr>
<tr><td>Hb</td><td>10.5 g/dL</td><td>12.0-16.0</td></tr>
<tr><td>Glu</td><td>150 mg/dL</td><td>70-99</td></tr>
</table>
</div>
</body>
</html>
'''

if __name__ == "__main__":
    wynik = parsuj_dane_medyczne(html_echo_ekg)
    
    print("=== TEST PARAMETRÓW ECHO/EKG + TABELA ===")
    print(f"Ilość parametrów laboratoryjnych: {len(wynik['wyniki_do_analizy'])}")
    print(f"Ilość procedur diagnostycznych: {len(wynik['opisy_procedur'])}")
    
    print("\n=== PARAMETRY Z OCENĄ ===")
    for param in wynik['wyniki_do_analizy']:
        print(f"- {param['parametr']}: {param['wynik']} -> {param['ocena']}")
        if param['norma']:
            print(f"  Norma: {param['norma']['min']}-{param['norma']['max']} {param['norma']['jednostka']}")
    
    if 'statystyki_norm' in wynik:
        stats = wynik['statystyki_norm']
        print(f"\n=== STATYSTYKI ===")
        print(f"W normie: {stats['norma']}, Za niskie: {stats['za_niskie']}, Za wysokie: {stats['za_wysokie']}")
        print(f"Procent nieprawidłowych: {stats['procent_nieprawidlowe']}%")