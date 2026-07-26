from bs4 import BeautifulSoup
import re
from collections import defaultdict
from datetime import datetime
try:
    from backend.medical_norms import MedicalNormsAnalyzer
except ImportError:
    from medical_norms import MedicalNormsAnalyzer

def deduplikuj_najswiezsze_wyniki(wszystkie_wyniki):
    """
    Deduplikuje wyniki - zostaw tylko najświeższy pomiar dla każdego parametru.
    Kluczowe dla pacjentów z intensywnym monitoringiem (np. po przeszczepieniu serca).
    """
    from collections import defaultdict
    
    # Grupuj parametry po nazwie
    parametry_grupowane = defaultdict(list)
    for wynik in wszystkie_wyniki:
        parametry_grupowane[wynik['parametr']].append(wynik)
    
    najswiezsze_wyniki = []
    
    for parametr, lista_wynikow in parametry_grupowane.items():
        # Sortuj według daty (najnowsze pierwsze)
        try:
            lista_wynikow_posortowana = sorted(
                lista_wynikow, 
                key=lambda x: datetime.strptime(x['data'], '%Y-%m-%d %H:%M:%S') if x['data'] else datetime.min,
                reverse=True
            )
        except (ValueError, TypeError):
            # Jeśli nie da się parsować daty, weź pierwszy wynik
            lista_wynikow_posortowana = lista_wynikow
        
        # Weź najświeższy (pierwszy po sortowaniu)
        if lista_wynikow_posortowana:
            najswiezsze_wyniki.append(lista_wynikow_posortowana[0])
    
    return najswiezsze_wyniki

def parsuj_dane_medyczne(html_content):
    """
    Parser: wyodrębnia sekcje (tytuł, pobyt, rozpoznania, wyniki badań, epikryza, zalecenia, procedury, konsultacje).
    Sekcja "Wyniki badań":
      - wykrywa bloki badań (np. POCT, MORFOLOGIA, SÓD, KREATYNINA W SUROWICY)
      - dla tabel: parametry, wyniki, normy z datami
    Zwraca:
      - wyniki_do_analizy: najnowszy wynik każdego parametru (nazwa, wynik, data, norma, badanie)
      - sekcje_tekstowe: pozostałe sekcje jako tekst do podglądu
      - opisy_procedur: procedury diagnostyczne (echokardiografia, itp.) osobno
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    sekcje_tekstowe = {}
    opisy_procedur = {}
    rtg_skierowania = []
    rtg_opisy = []
    wyniki_wszystkie = []
    # 1. Wyodrębnij sekcje tekstowe (tytuł, pobyt, rozpoznania, epikryza, zalecenia, procedury, konsultacje)
    doc_body = soup.find('div', class_='doc_body')
    if not doc_body:
        # Fallback - jeśli nie ma klas CSS, użyj całego dokumentu
        doc_body = soup.find('body') or soup
    
    sekcje = doc_body.find_all('div', class_='section_element_1')
    if not sekcje:
        # Fallback - jeśli nie ma klas CSS, poszukaj sekcji w inny sposób
        # Sprawdź czy jest sekcja "WYNIKI BADAŃ" bezpośrednio w tekście
        caly_tekst = doc_body.get_text(separator='\n', strip=True)
        if 'WYNIKI BADAŃ' in caly_tekst:
            # Utwórz sztuczną sekcję
            sekcje = [doc_body]  # Cały dokument jako jedna sekcja
    
    for sekcja in sekcje:
        tytul = sekcja.find(class_='section_title_1')
        if tytul:
            nazwa = tytul.get_text(strip=True).upper()
        else:
            # np. pobyty na oddziałach - sprawdź czy zawiera "WYNIKI BADAŃ"
            tekst_sekcji = sekcja.get_text(strip=True)
            if 'WYNIKI BADAŃ' in tekst_sekcji:
                nazwa = 'WYNIKI BADAŃ'
            else:
                nazwa = tekst_sekcji[:30]
        tekst = sekcja.get_text(separator='\n', strip=True)
        
        # 2. Sekcja "WYNIKI BADAŃ" – analiza parametrów i procedur
        if 'WYNIKI BADAŃ' in nazwa:
            # Najpierw sprawdź czy cała sekcja zawiera procedury diagnostyczne
            tekst_sekcji = sekcja.get_text(separator='\n', strip=True)
            
            # Jeśli znajdziemy procedury, wyciągnij je przed analizą tabel
            if any(proc in tekst_sekcji.upper() for proc in ['ECHOKARDIOGRAFIA PRZEZKLATKOWA', 'ECHOKARDIOGRAFIA', 'BIOPSJA SERCA', 'ELEKTROKARDIOGRAFIA', 'EKG 12-ODPROWADZEŃ', 'EKG (', 'GASTROSKOPIA', 'RTG KLATKI']):
                # Podziel na bloki procedur
                bloki_procedur = []
                
                # Szukaj bloków zaczynających się od nazw procedur
                linie = tekst_sekcji.split('\n')
                aktualny_blok = []
                w_procedurze = False
                
                for linia in linie:
                    if any(proc in linia.upper() for proc in ['ECHOKARDIOGRAFIA PRZEZKLATKOWA', 'ECHOKARDIOGRAFIA', 'BIOPSJA SERCA', 'ELEKTROKARDIOGRAFIA', 'EKG 12-ODPROWADZEŃ', 'EKG (', 'GASTROSKOPIA', 'RTG KLATKI']):
                        # Rozpoczyna się nowa procedura
                        if aktualny_blok and w_procedurze:
                            bloki_procedur.append('\n'.join(aktualny_blok))
                        aktualny_blok = [linia]
                        w_procedurze = True
                    elif w_procedurze:
                        aktualny_blok.append(linia)
                
                # Dodaj ostatni blok
                if aktualny_blok and w_procedurze:
                    bloki_procedur.append('\n'.join(aktualny_blok))
                
                # Przetwórz bloki procedur
                for blok in bloki_procedur:
                    blok_stripped = blok.strip()
                    if not blok_stripped:  # Pomiń puste bloki
                        continue
                    
                    # Sprawdź czy to skierowanie (krótki tekst bez wyników)
                    if len(blok_stripped.split('\n')) <= 2 and any(skip in blok_stripped.lower() for skip in ['skierowanie', 'zlecenie', 'proszę o']):
                        continue  # Pomiń skierowania
                        
                    if 'ECHOKARDIOGRAFIA PRZEZKLATKOWA' in blok.upper():
                        # Wyciągnij pełną nazwę z pierwszej linii
                        pierwsza_linia = blok_stripped.split('\n')[0]
                        if '(' in pierwsza_linia and ')' in pierwsza_linia:
                            nazwa_proc = pierwsza_linia
                        else:
                            nazwa_proc = "ECHOKARDIOGRAFIA PRZEZKLATKOWA TTE"
                        if nazwa_proc not in opisy_procedur and blok_stripped not in opisy_procedur.values():  # Unikaj duplikatów
                            opisy_procedur[nazwa_proc] = blok_stripped
                    elif 'ECHOKARDIOGRAFIA (' in blok.upper() and 'PRZEZKLATKOWA' not in blok.upper():
                        # Echokardiografia bez określenia "przezklatkowa"
                        pierwsza_linia = blok_stripped.split('\n')[0]
                        if pierwsza_linia not in opisy_procedur and blok_stripped not in opisy_procedur.values():  # Unikaj duplikatów
                            opisy_procedur[pierwsza_linia] = blok_stripped
                    elif 'GASTROSKOPIA' in blok.upper():
                        # Gastroskopia
                        pierwsza_linia = blok_stripped.split('\n')[0]
                        if pierwsza_linia not in opisy_procedur and blok_stripped not in opisy_procedur.values():  # Unikaj duplikatów
                            opisy_procedur[pierwsza_linia] = blok_stripped
                    elif 'BIOPSJA SERCA' in blok.upper():
                        # Wyciągnij pełną nazwę z pierwszej linii
                        pierwsza_linia = blok_stripped.split('\n')[0]
                        if pierwsza_linia not in opisy_procedur and blok_stripped not in opisy_procedur.values():  # Unikaj duplikatów
                            opisy_procedur[pierwsza_linia] = blok_stripped
                    elif 'ELEKTROKARDIOGRAFIA' in blok.upper() or 'EKG 12-ODPROWADZEŃ' in blok.upper() or 'EKG (' in blok.upper():
                        # Wyciągnij pełną nazwę z pierwszej linii  
                        pierwsza_linia = blok_stripped.split('\n')[0]
                        if pierwsza_linia not in opisy_procedur and blok_stripped not in opisy_procedur.values():  # Unikaj duplikatów
                            opisy_procedur[pierwsza_linia] = blok_stripped
                    elif 'RTG KLATKI' in blok.upper():
                        # Rozdziel skierowania i opisy RTG
                        if ('skierow' in blok_stripped.lower() or 'skierowanie' in blok_stripped.lower() or len(blok_stripped.split('\n')) <= 2) and len(blok_stripped) < 200:
                            rtg_skierowania.append(blok_stripped)
                        elif len(blok_stripped) > 50:
                            rtg_opisy.append(blok_stripped)
            
            # Teraz przetwórz tabele dla parametrów laboratoryjnych
            for tabela in sekcja.find_all('table'):
                badanie = None
                data_badania = None
                parametry = []
                for row in tabela.find_all('tr'):
                    komorki = row.find_all(['td', 'th'])
                    if len(komorki) == 1 and komorki[0].has_attr('colspan') and komorki[0]['colspan'] == '3':
                        # Nagłówek badania z datą
                        naglowek = komorki[0].get_text(strip=True)
                        m = re.match(r'(.+?)\s*\((\d{4}-\d{2}-\d{2}.*?)\)', naglowek)
                        if m:
                            badanie = m.group(1).strip()
                            data_badania = m.group(2).strip()
                        else:
                            badanie = naglowek.strip()
                            data_badania = None
                    elif len(komorki) >= 2 and badanie:
                        nazwa_param = komorki[0].get_text(strip=True)
                        wynik = komorki[1].get_text(strip=True)
                        zakres = komorki[2].get_text(strip=True) if len(komorki) > 2 else ''
                        

                        # Rozróżnij parametry z moczu, ale NIE doklejaj do parametrów typowo krwiopochodnych
                        if badanie and any(term in badanie.lower() for term in ['mocz', 'urine', 'badanie ogólne moczu']):
                            # Lista parametrów, które NIE są badaniem moczu, nawet jeśli pojawią się w tej sekcji
                            NIE_MOCZOWE = [
                                'mocznik', 'urea', 'kwas moczowy', 'uric acid', 'kreatynina', 'bun',
                                'glukoza', 'glucose', 'sód', 'potas', 'chlorki', 'wapń', 'fosfor', 'magnes',
                                'bilirubina', 'albumina', 'białko', 'triglicerydy', 'cholesterol', 'ldl', 'hdl',
                                'alt', 'ast', 'ggt', 'alp', 'ldh', 'troponina', 'ntprobnp', 'd-dimery', 'crp',
                                'żelazo', 'ferrytyna', 'hemoglobina', 'hematokryt', 'erytrocyty', 'leukocyty', 'płytki'
                            ]
                            # Sprawdź, czy parametr NIE jest na liście wyjątków
                            if not any(nazwa_param.lower().startswith(n) for n in NIE_MOCZOWE):
                                nazwa_param = f"{nazwa_param} [badanie moczu]"
                        
                        wyniki_wszystkie.append({
                            'parametr': nazwa_param,
                            'wynik': wynik,
                            'zakres': zakres,
                            'data': data_badania,
                            'badanie': badanie
                        })
            
            # Resztę sekcji "WYNIKI BADAŃ" (po usunięciu procedur) dodaj jako sekcję tekstową
            # ale tylko jeśli nie zawiera procedur
            zawiera_procedury = any(proc in tekst_sekcji.upper() for proc in ['ECHOKARDIOGRAFIA PRZEZKLATKOWA', 'ECHOKARDIOGRAFIA', 'BIOPSJA SERCA', 'ELEKTROKARDIOGRAFIA', 'EKG 12-ODPROWADZEŃ', 'EKG (', 'GASTROSKOPIA', 'RTG KLATKI'])
            if not zawiera_procedury:
                sekcje_tekstowe[nazwa] = tekst
            else:
                pass  # Procedury są wyciągane osobno
        else:
            # Inne sekcje (epikryza, zalecenia, rozpoznania, itp.)
            sekcje_tekstowe[nazwa] = tekst
    # 3. Pogrupuj wyniki według badań (zachowaj strukturę oryginalną)
    from collections import OrderedDict
    badania_grupy = OrderedDict()
    
    for w in wyniki_wszystkie:
        # Utwórz klucz grupy badania
        badanie_klucz = f"{w['badanie']} ({w['data']})" if w['data'] else w['badanie']
        
        if badanie_klucz not in badania_grupy:
            badania_grupy[badanie_klucz] = {
                'nazwa_badania': w['badanie'],
                'data_badania': w['data'],
                'parametry': []
            }
        
        badania_grupy[badanie_klucz]['parametry'].append(w)
    
    # Dla kompatybilności wstecznej - płaska lista parametrów
    # DEDUPLIKACJA: zostaw tylko najświeższy wynik dla każdego parametru
    wyniki_do_analizy = deduplikuj_najswiezsze_wyniki(wyniki_wszystkie)
    
    # === ANALIZA NORM MEDYCZNYCH ===
    print(f"[PARSER DEBUG] Przed analizą: {len(wyniki_do_analizy)} parametrów")
    analyzer = MedicalNormsAnalyzer()
    wyniki_z_ocena = analyzer.analizuj_wszystkie_parametry(wyniki_do_analizy)
    # WYMUSZ: dla każdego wyniku rozwiąż normę do dict (rekurencyjnie, jak w MedicalNormsAnalyzer)
    for w in wyniki_z_ocena:
        if w.get('norma') and not isinstance(w['norma'], dict):
            # Rozwiąż alias do końca
            w['norma'] = analyzer._rozwiaz_norme_alias(w['norma'])
    print(f"[PARSER DEBUG] Po analizie: {len(wyniki_z_ocena)} parametrów")
    statystyki_norm = analyzer.get_statystyki_ocen(wyniki_z_ocena)
    
    # Pogrupuj parametry z ocenami według badań
    badania_z_ocenami = OrderedDict()
    for w in wyniki_z_ocena:
        badanie_klucz = f"{w['badanie']} ({w['data']})" if w['data'] else w['badanie']
        
        if badanie_klucz not in badania_z_ocenami:
            badania_z_ocenami[badanie_klucz] = {
                'nazwa_badania': w['badanie'],
                'data_badania': w['data'],
                'parametry': []
            }
        
        badania_z_ocenami[badanie_klucz]['parametry'].append(w)
    
    # Specjalna logika: RTG KLATKI PIERSIOWEJ – usuwanie duplikatu i łączenie skierowań z opisami
    if len(rtg_skierowania) > 5:
        # Usuń pierwsze skierowanie (duplikat daty/godziny)
        rtg_skierowania = rtg_skierowania[1:]
    # Połącz skierowania z opisami (po kolejności)
    for i in range(min(len(rtg_skierowania), len(rtg_opisy))):
        tytul = f"RTG KLATKI PIERSIOWEJ {i+1}"
        polaczony = rtg_skierowania[i] + "\n\n" + rtg_opisy[i]
        if tytul not in opisy_procedur and polaczony not in opisy_procedur.values():  # Unikaj duplikatów
            opisy_procedur[tytul] = polaczony
    # Dodaj pozostałe procedury
    opisy_procedur_filtered = {k: v for k, v in opisy_procedur.items() if v and v.strip()}
    
    # Dodatkowa deduplikacja: usuń duplikaty wartości (identyczne opisy procedur)
    seen_values = set()
    opisy_procedur_deduplicated = {}
    for k, v in opisy_procedur_filtered.items():
        if v not in seen_values:
            opisy_procedur_deduplicated[k] = v
            seen_values.add(v)

    # Uzupełnij pole 'zakres' dla każdego wyniku
    for w in wyniki_z_ocena:
        # Jeśli zakres jest pusty lub nie istnieje, wypełnij na podstawie normy
        if not w.get('zakres') or w.get('zakres') == '':
            norma = w.get('norma')
            zakres = ''
            if isinstance(norma, dict):
                min_val = norma.get('min')
                max_val = norma.get('max')
                opis = norma.get('opis')
                if min_val is not None and max_val is not None:
                    zakres = f"{min_val} - {max_val}"
                elif opis:
                    zakres = opis
            elif isinstance(norma, str) and norma:  # Jeśli norma to niepusty string
                zakres = norma

            # Jeśli udało się ustalić zakres, przypisz go
            if zakres:
                w['zakres'] = zakres

    # Diagnostyka - wyświetl pierwsze 5 wyników
    print("\n--- DIAGNOSTYKA ZAKRESÓW ---")
    for idx, w in enumerate(wyniki_z_ocena[:5]):
        print(f"Parametr {idx+1}: {w['parametr']}")
        print(f"  - zakres po uzupełnieniu: '{w.get('zakres', 'BRAK')}'")
        print(f"  - norma: {type(w.get('norma'))}: {w.get('norma')}")
        print(f"  - wynik: {w['wynik']}")

    # Dodaj sekcję "Badania" jeśli są opisy procedur
    if opisy_procedur_deduplicated:
        badania_tekst = ""
        for nazwa, opis in opisy_procedur_deduplicated.items():
            badania_tekst += f"{nazwa}\n{opis}\n\n"
        
        # Usuń duplikaty linii w sekcji "Badania"
        linie = badania_tekst.strip().split('\n')
        unikalne_linie = []
        seen = set()
        for linia in linie:
            linia_stripped = linia.strip()
            if linia_stripped and linia_stripped not in seen:
                unikalne_linie.append(linia)
                seen.add(linia_stripped)
        
        sekcje_tekstowe['Badania'] = '\n'.join(unikalne_linie)

    return {
        'wyniki_do_analizy': wyniki_z_ocena,  # Płaska lista dla kompatybilności
        'badania_grupowane': badania_z_ocenami,  # Nowa struktura pogrupowana
        'sekcje_tekstowe': sekcje_tekstowe, 
        'opisy_procedur': opisy_procedur_deduplicated,
        'statystyki_norm': statystyki_norm
    }
