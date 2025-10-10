import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from medical_aggregator import ParametrHistoryczny, MedicalDataAggregator

@dataclass
class TrendAnalysis:
    """Analiza trendu dla parametru"""
    parametr: str
    liczba_punktow: int
    okres_dni: int
    trend_kierunek: str  # 'wzrostowy', 'spadkowy', 'stabilny'
    zmiana_calkowita: float
    zmiana_procent: float
    wspolczynnik_korelacji: float
    wartosci_w_normie_procent: float
    ostatni_status: str
    przewidywana_wartosc_30dni: Optional[float]

class MedicalTrendsAnalyzer:
    """Klasa do zaawansowanej analizy trendów medycznych"""
    
    def __init__(self, aggregator: MedicalDataAggregator):
        self.aggregator = aggregator
    
    def analiza_trendu_parametru(self, nazwa_parametru: str) -> Optional[TrendAnalysis]:
        """
        Przeprowadza pełną analizę trendu dla danego parametru
        """
        historia = self.aggregator.get_historia_parametru(nazwa_parametru)
        if len(historia) < 3:
            return None
        
        # Filtruj tylko wartości numeryczne
        punkty_numeryczne = [(h.data, h.wartosc_numeryczna, h.ocena) for h in historia 
                            if h.wartosc_numeryczna is not None]
        
        if len(punkty_numeryczne) < 3:
            return None
        
        daty, wartosci, oceny = zip(*punkty_numeryczne)
        
        # Konwertuj daty do dni od pierwszego pomiaru
        pierwsza_data = min(daty)
        dni = [(data - pierwsza_data).days for data in daty]
        
        # Oblicz trend liniowy
        try:
            # Sprawdź czy wszystkie wartości są identyczne
            if len(set(wartosci)) == 1:
                korelacja = 0
                slope = 0
                przewidywana_30dni = wartosci[0]  # wartość stała
            elif len(dni) > 1:
                korelacja = np.corrcoef(dni, wartosci)[0, 1]
                if np.isnan(korelacja):
                    korelacja = 0
                
                # Regresja liniowa dla przewidywania
                slope, intercept = np.polyfit(dni, wartosci, 1)
                przewidywana_30dni = slope * (max(dni) + 30) + intercept
            else:
                korelacja = 0
                slope = 0
                przewidywana_30dni = None
        except (np.linalg.LinAlgError, ValueError):
            # W przypadku problemów numerycznych
            korelacja = 0
            slope = 0
            przewidywana_30dni = np.mean(wartosci) if wartosci else None
        
        # Kierunek trendu
        if korelacja > 0.3:
            kierunek = 'wzrostowy'
        elif korelacja < -0.3:
            kierunek = 'spadkowy'
        else:
            kierunek = 'stabilny'
        
        # Statystyki
        zmiana_calkowita = wartosci[-1] - wartosci[0]
        zmiana_procent = (zmiana_calkowita / wartosci[0]) * 100 if wartosci[0] != 0 else 0
        
        # Procent wartości w normie
        w_normie = sum(1 for ocena in oceny if ocena == 'norma')
        procent_w_normie = (w_normie / len(oceny)) * 100
        
        return TrendAnalysis(
            parametr=nazwa_parametru,
            liczba_punktow=len(punkty_numeryczne),
            okres_dni=(max(daty) - min(daty)).days,
            trend_kierunek=kierunek,
            zmiana_calkowita=zmiana_calkowita,
            zmiana_procent=zmiana_procent,
            wspolczynnik_korelacji=korelacja,
            wartosci_w_normie_procent=procent_w_normie,
            ostatni_status=oceny[-1],
            przewidywana_wartosc_30dni=przewidywana_30dni
        )
    
    def znajdz_parametry_problematyczne(self, min_pomiarow: int = 5) -> List[Dict]:
        """
        Znajduje parametry, które wymagają uwagi
        """
        problematyczne = []
        
        parametry_z_historia = self.aggregator.get_parametry_z_historia(min_pomiarow)
        
        for parametr in parametry_z_historia:
            analiza = self.analiza_trendu_parametru(parametr)
            if not analiza:
                continue
            
            # Kryteria problematyczne
            problemy = []
            
            # 1. Mało wartości w normie
            if analiza.wartosci_w_normie_procent < 50:
                problemy.append(f"Tylko {analiza.wartosci_w_normie_procent:.1f}% wartości w normie")
            
            # 2. Silny trend wzrostowy przy parametrach, które powinny być niskie
            if analiza.trend_kierunek == 'wzrostowy' and analiza.wspolczynnik_korelacji > 0.7:
                if any(keyword in parametr.lower() for keyword in ['kreatynina', 'mocznik', 'glukoza']):
                    problemy.append(f"Silny trend wzrostowy ({analiza.zmiana_procent:+.1f}%)")
            
            # 3. Ostatni pomiar nieprawidłowy
            if analiza.ostatni_status in ['za_wysokie', 'za_niskie', 'nieprawidłowe']:
                problemy.append(f"Ostatni pomiar: {analiza.ostatni_status}")
            
            # 4. Duża zmiana procentowa
            if abs(analiza.zmiana_procent) > 50:
                problemy.append(f"Duża zmiana: {analiza.zmiana_procent:+.1f}%")
            
            if problemy:
                problematyczne.append({
                    'parametr': parametr,
                    'analiza': analiza,
                    'problemy': problemy,
                    'priorytet': len(problemy) + (1 if analiza.wartosci_w_normie_procent < 30 else 0)
                })
        
        # Sortuj według priorytetu
        problematyczne.sort(key=lambda x: x['priorytet'], reverse=True)
        return problematyczne
    
    def generuj_dane_dla_wykresu(self, nazwa_parametru: str) -> Dict:
        """
        Generuje dane w formacie przygotowanym dla Chart.js
        """
        historia = self.aggregator.get_historia_parametru(nazwa_parametru)
        if not historia:
            return {}
        
        # Przygotuj dane dla wykresu
        labels = []
        dane_wartosci = []
        kolory_punktow = []
        
        # Pobierz normę
        norma = historia[0].norma if historia[0].norma else None
        
        for wpis in historia:
            if wpis.wartosc_numeryczna is not None:
                labels.append(wpis.data.strftime('%Y-%m-%d'))
                dane_wartosci.append(wpis.wartosc_numeryczna)
                
                # Kolor punktu na podstawie oceny
                if wpis.ocena == 'norma':
                    kolory_punktow.append('#4CAF50')  # zielony
                elif wpis.ocena == 'za_wysokie':
                    kolory_punktow.append('#F44336')  # czerwony
                elif wpis.ocena == 'za_niskie':
                    kolory_punktow.append('#2196F3')  # niebieski
                elif wpis.ocena == 'nieprawidłowe':
                    kolory_punktow.append('#FF9800')  # pomarańczowy
                else:
                    kolory_punktow.append('#757575')  # szary
        
        # Linie norm (jeśli dostępne)
        linie_norm = []
        if norma and norma.get('typ') != 'opisowy':
            min_norma = norma.get('min')
            max_norma = norma.get('max')
            
            if min_norma is not None:
                linie_norm.append({
                    'label': 'Dolna granica normy',
                    'data': [min_norma] * len(labels),
                    'borderColor': '#FFC107',
                    'backgroundColor': 'transparent',
                    'borderDash': [5, 5],
                    'pointRadius': 0
                })
            
            if max_norma is not None:
                linie_norm.append({
                    'label': 'Górna granica normy', 
                    'data': [max_norma] * len(labels),
                    'borderColor': '#FFC107',
                    'backgroundColor': 'transparent',
                    'borderDash': [5, 5],
                    'pointRadius': 0
                })
        
        # Przygotuj tła stref
        annotations = []
        if norma and norma.get('typ') != 'opisowy':
            min_val = min(dane_wartosci) if dane_wartosci else 0
            max_val = max(dane_wartosci) if dane_wartosci else 100
            min_norma = norma.get('min', min_val)
            max_norma = norma.get('max', max_val)
            
            # Strefa "za niskie" (poniżej min_norma)
            annotations.append({
                'type': 'box',
                'yMin': min_val - (max_val - min_val) * 0.1,
                'yMax': min_norma,
                'backgroundColor': 'rgba(33, 150, 243, 0.1)',
                'borderWidth': 0,
                'label': {
                    'content': 'Za niskie',
                    'enabled': True,
                    'position': 'center'
                }
            })
            
            # Strefa "norma" (między min_norma a max_norma)
            annotations.append({
                'type': 'box',
                'yMin': min_norma,
                'yMax': max_norma,
                'backgroundColor': 'rgba(76, 175, 80, 0.1)',
                'borderWidth': 0,
                'label': {
                    'content': 'Norma',
                    'enabled': True,
                    'position': 'center'
                }
            })
            
            # Strefa "za wysokie" (powyżej max_norma)
            annotations.append({
                'type': 'box',
                'yMin': max_norma,
                'yMax': max_val + (max_val - min_val) * 0.1,
                'backgroundColor': 'rgba(244, 67, 54, 0.1)',
                'borderWidth': 0,
                'label': {
                    'content': 'Za wysokie',
                    'enabled': True,
                    'position': 'center'
                }
            })
        
        return {
            'labels': labels,
            'datasets': [
                {
                    'label': nazwa_parametru,
                    'data': dane_wartosci,
                    'borderColor': '#1976D2',
                    'backgroundColor': kolory_punktow,
                    'pointBackgroundColor': kolory_punktow,
                    'pointBorderColor': '#fff',
                    'pointBorderWidth': 2,
                    'pointRadius': 6,
                    'fill': False,
                    'tension': 0.1
                }
            ] + linie_norm,
            'annotations': annotations,
            'parametr_info': {
                'nazwa': nazwa_parametru,
                'jednostka': norma.get('jednostka', '') if norma else '',
                'norma_min': norma.get('min') if norma else None,
                'norma_max': norma.get('max') if norma else None,
                'typ_normy': norma.get('typ', 'numeryczna') if norma else 'numeryczna'
            }
        }
    
    def generuj_raport_trendow(self, top_n: int = 20) -> Dict:
        """
        Generuje kompleksowy raport trendów dla najważniejszych parametrów
        """
        parametry_z_historia = self.aggregator.get_parametry_z_historia(min_punktow=5)
        
        analizy = []
        for parametr in parametry_z_historia:
            analiza = self.analiza_trendu_parametru(parametr)
            if analiza:
                analizy.append(analiza)
        
        # Sortuj według znaczenia (liczba punktów * korelacja)
        analizy.sort(key=lambda x: x.liczba_punktow * abs(x.wspolczynnik_korelacji), reverse=True)
        
        return {
            'data_generowania': datetime.now().isoformat(),
            'liczba_parametrow': len(analizy),
            'okres_analizy': f"{min(a.okres_dni for a in analizy)} - {max(a.okres_dni for a in analizy)} dni",
            'top_parametry': analizy[:top_n],
            'problematyczne': self.znajdz_parametry_problematyczne(),
            'statystyki_globalne': {
                'parametry_wzrostowe': len([a for a in analizy if a.trend_kierunek == 'wzrostowy']),
                'parametry_spadkowe': len([a for a in analizy if a.trend_kierunek == 'spadkowy']),
                'parametry_stabilne': len([a for a in analizy if a.trend_kierunek == 'stabilny']),
                'sredni_procent_w_normie': np.mean([a.wartosci_w_normie_procent for a in analizy])
            }
        }


# Test funkcji
if __name__ == "__main__":
    # Test analizy trendów
    aggregator = MedicalDataAggregator()
    aggregator.zaladuj_wszystkie_dane()
    
    analyzer = MedicalTrendsAnalyzer(aggregator)
    
    # Analiza konkretnego parametru
    analiza_hgb = analyzer.analiza_trendu_parametru('HEMOGLOBINA')
    if analiza_hgb:
        print(f"Analiza HEMOGLOBINA:")
        print(f"  Trend: {analiza_hgb.trend_kierunek}")
        print(f"  Zmiana: {analiza_hgb.zmiana_procent:.1f}%")
        print(f"  W normie: {analiza_hgb.wartosci_w_normie_procent:.1f}%")
    
    # Parametry problematyczne
    problematyczne = analyzer.znajdz_parametry_problematyczne()
    print(f"\nParametry problematyczne: {len(problematyczne)}")
    for p in problematyczne[:3]:
        print(f"  {p['parametr']}: {', '.join(p['problemy'])}")