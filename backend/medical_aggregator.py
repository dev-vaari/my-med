import os
import glob
from datetime import datetime
from typing import List, Dict, Optional
import re
from dataclasses import dataclass
try:
    from backend.parser import parsuj_dane_medyczne
except ImportError:
    from parser import parsuj_dane_medyczne

try:
    from backend.medical_norms import MedicalNormsAnalyzer
except ImportError:
    from medical_norms import MedicalNormsAnalyzer

@dataclass
class ParametrHistoryczny:
    """Pojedynczy wpis parametru z historia"""
    parametr: str
    wynik: str
    wartosc_numeryczna: Optional[float]
    data: datetime
    plik_zrodlowy: str
    badanie: str
    ocena: str
    norma: Optional[Dict]
    status_class: str

class MedicalDataAggregator:
    """Klasa do agregacji i analizy danych medycznych z wielu plików"""
    
    def __init__(self, htmls_directory: str = None):
        # Użyj zmiennej środowiskowej jeśli jest ustawiona, inaczej domyślny katalog
        if htmls_directory is None:
            htmls_directory = os.environ.get('HTMLS_DIR', '/home/vaari/.htmls')
        
        self.htmls_dir = htmls_directory
        self.analyzer = MedicalNormsAnalyzer()
        self.historia_parametrow = {}  # parametr -> lista ParametrHistoryczny
        
    def skanuj_pliki_html(self) -> List[str]:
        """
        Skanuje katalog ~/.htmls i zwraca posortowaną listę plików HTML
        Sortuje chronologicznie na podstawie nazwy pliku (zakłada format DD.MM.YYYY.html)
        """
        print(f"Skanowanie katalogu: {self.htmls_dir}")
        
        # Znajdź wszystkie pliki .html
        pattern = os.path.join(self.htmls_dir, "*.html")
        pliki = glob.glob(pattern)
        
        print(f"Znaleziono {len(pliki)} plików HTML")
        
        # Sortuj chronologicznie
        def extract_date_from_filename(filepath):
            """Wyciąga datę z nazwy pliku typu DD.MM.YYYY.html"""
            filename = os.path.basename(filepath)
            # Wzorzec dla daty w nazwie pliku
            date_pattern = r'(\d{1,2})\.(\d{1,2})\.(\d{4})'
            match = re.search(date_pattern, filename)
            if match:
                day, month, year = match.groups()
                try:
                    return datetime(int(year), int(month), int(day))
                except ValueError:
                    pass
            # Jeśli nie można wyciągnąć daty, użyj daty modyfikacji pliku
            return datetime.fromtimestamp(os.path.getmtime(filepath))
        
        pliki_z_datami = [(plik, extract_date_from_filename(plik)) for plik in pliki]
        pliki_z_datami.sort(key=lambda x: x[1])  # Sortuj po dacie
        
        sorted_files = [plik for plik, data in pliki_z_datami]
        
        print("Pliki posortowane chronologicznie:")
        for plik, data in pliki_z_datami[:5]:  # Pokaż pierwsze 5
            print(f"  {os.path.basename(plik)} -> {data.strftime('%Y-%m-%d')}")
        if len(pliki_z_datami) > 5:
            print(f"  ... i {len(pliki_z_datami) - 5} więcej")
            
        return sorted_files
    
    def zaladuj_wszystkie_dane(self) -> Dict[str, int]:
        """
        Ładuje i analizuje wszystkie pliki HTML z katalogu
        Zwraca statystyki ładowania
        """
        pliki = self.skanuj_pliki_html()
        
        statystyki = {
            'pliki_przetworzone': 0,
            'pliki_z_bledami': 0,
            'parametry_znalezione': 0,
            'parametry_z_normami': 0
        }
        
        for plik in pliki:
            try:
                print(f"Przetwarzam: {os.path.basename(plik)}")
                
                # Wczytaj i parsuj plik
                with open(plik, 'r', encoding='utf-8') as f:
                    html_content = f.read()
                
                wyniki = parsuj_dane_medyczne(html_content)
                
                # Wyciągnij datę pliku dla kontekstu
                data_pliku = self._extract_date_from_filename(plik)
                
                # Dodaj wszystkie parametry do historii
                for param in wyniki.get('wyniki_do_analizy', []):
                    self._dodaj_do_historii(param, plik, data_pliku)
                    statystyki['parametry_znalezione'] += 1
                    if param.get('norma'):
                        statystyki['parametry_z_normami'] += 1
                
                statystyki['pliki_przetworzone'] += 1
                
            except Exception as e:
                print(f"Błąd podczas przetwarzania {plik}: {e}")
                statystyki['pliki_z_bledami'] += 1
        
        print(f"\n=== STATYSTYKI ŁADOWANIA ===")
        for klucz, wartosc in statystyki.items():
            print(f"{klucz}: {wartosc}")
        
        print(f"\nZnalezione parametry unikalne: {len(self.historia_parametrow)}")
        
        return statystyki
    
    def _extract_date_from_filename(self, filepath: str) -> datetime:
        """Pomocnicza funkcja do wyciągania daty z nazwy pliku"""
        filename = os.path.basename(filepath)
        date_pattern = r'(\d{1,2})\.(\d{1,2})\.(\d{4})'
        match = re.search(date_pattern, filename)
        if match:
            day, month, year = match.groups()
            try:
                return datetime(int(year), int(month), int(day))
            except ValueError:
                pass
        return datetime.fromtimestamp(os.path.getmtime(filepath))
    
    def _dodaj_do_historii(self, param: Dict, plik: str, data_pliku: datetime):
        """Dodaje parametr do historii (z normalizacją nazwy)"""
        analyzer = MedicalNormsAnalyzer()
        nazwa_parametru_oryg = param.get('parametr', '')
        nazwa_parametru = analyzer.znormalizuj_nazwe_parametru(nazwa_parametru_oryg)

        # Utwórz wpis historyczny
        wpis = ParametrHistoryczny(
            parametr=nazwa_parametru,
            wynik=param.get('wynik', ''),
            wartosc_numeryczna=param.get('wartosc'),
            data=data_pliku,
            plik_zrodlowy=os.path.basename(plik),
            badanie=param.get('badanie', ''),
            ocena=param.get('ocena', ''),
            norma=param.get('norma'),
            status_class=param.get('status_class', '')
        )

        # Dodaj do historii pod znormalizowaną nazwą
        if nazwa_parametru not in self.historia_parametrow:
            self.historia_parametrow[nazwa_parametru] = []

        self.historia_parametrow[nazwa_parametru].append(wpis)
    
    def get_parametry_z_historia(self, min_punktow: int = 2) -> List[str]:
        """
        Zwraca listę parametrów, które mają co najmniej min_punktow pomiarów
        """
        parametry_z_historia = []
        for parametr, historia in self.historia_parametrow.items():
            if len(historia) >= min_punktow:
                parametry_z_historia.append(parametr)
        
        return sorted(parametry_z_historia)
    
    def get_historia_parametru(self, nazwa_parametru: str) -> List[ParametrHistoryczny]:
        """
        Zwraca historię pomiarów dla danego parametru, posortowaną chronologicznie.
        Jeśli nie znajdzie po oryginalnej nazwie, próbuje po znormalizowanej (aliasy).
        """
        if nazwa_parametru in self.historia_parametrow:
            historia = self.historia_parametrow[nazwa_parametru]
            return sorted(historia, key=lambda x: x.data)
        # Spróbuj po znormalizowanej nazwie
        analyzer = MedicalNormsAnalyzer()
        norm_name = analyzer.znormalizuj_nazwe_parametru(nazwa_parametru)
        if norm_name in self.historia_parametrow:
            historia = self.historia_parametrow[norm_name]
            return sorted(historia, key=lambda x: x.data)
        return []
    
    def get_statystyki_parametru(self, nazwa_parametru: str) -> Dict:
        """
        Oblicza statystyki dla danego parametru
        """
        historia = self.get_historia_parametru(nazwa_parametru)
        if not historia:
            return {}
        
        # Filtruj tylko wartości numeryczne
        wartosci_numeryczne = [h.wartosc_numeryczna for h in historia if h.wartosc_numeryczna is not None]
        
        statystyki = {
            'nazwa_parametru': nazwa_parametru,
            'liczba_pomiarow': len(historia),
            'liczba_pomiarow_numerycznych': len(wartosci_numeryczne),
            'pierwsza_data': historia[0].data,
            'ostatnia_data': historia[-1].data,
            'norma': historia[0].norma if historia[0].norma else None
        }
        
        if wartosci_numeryczne:
            statystyki.update({
                'wartosc_min': min(wartosci_numeryczne),
                'wartosc_max': max(wartosci_numeryczne),
                'wartosc_srednia': sum(wartosci_numeryczne) / len(wartosci_numeryczne),
                'ostatnia_wartosc': wartosci_numeryczne[-1] if wartosci_numeryczne else None
            })
            
            # Trend (prosta regresja liniowa)
            if len(wartosci_numeryczne) >= 2:
                statystyki['trend'] = self._oblicz_trend(historia, wartosci_numeryczne)
        
        return statystyki
    
    def _oblicz_trend(self, historia: List[ParametrHistoryczny], wartosci: List[float]) -> str:
        """
        Oblicza trend wartości (wzrost/spadek/stabilny)
        Prosta implementacja na podstawie pierwszej i ostatniej wartości
        """
        if len(wartosci) < 2:
            return 'nieznany'
        
        pierwsza = wartosci[0]
        ostatnia = wartosci[-1]
        
        zmiana_proc = ((ostatnia - pierwsza) / pierwsza) * 100 if pierwsza != 0 else 0
        
        if zmiana_proc > 5:
            return 'wzrostowy'
        elif zmiana_proc < -5:
            return 'spadkowy'
        else:
            return 'stabilny'


# Funkcja testowa
if __name__ == "__main__":
    aggregator = MedicalDataAggregator()
    statystyki = aggregator.zaladuj_wszystkie_dane()
    
    # Pokaż parametry z historią
    parametry_z_historia = aggregator.get_parametry_z_historia(min_punktow=3)
    print(f"\nParametry z co najmniej 3 pomiarami: {len(parametry_z_historia)}")
    
    # Przykładowe statystyki dla pierwszych 5 parametrów
    for parametr in parametry_z_historia[:5]:
        stats = aggregator.get_statystyki_parametru(parametr)
        print(f"\n{parametr}:")
        print(f"  Pomiary: {stats.get('liczba_pomiarow', 0)}")
        print(f"  Zakres dat: {stats.get('pierwsza_data', '')} - {stats.get('ostatnia_data', '')}")
        if stats.get('wartosc_srednia'):
            print(f"  Średnia: {stats['wartosc_srednia']:.2f}")
            print(f"  Trend: {stats.get('trend', 'nieznany')}")