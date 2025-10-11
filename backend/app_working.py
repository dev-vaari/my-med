from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from parser import parsuj_dane_medyczne
from medical_norms import MedicalNormsAnalyzer
from medical_aggregator import MedicalDataAggregator
from medical_trends import MedicalTrendsAnalyzer

app = Flask(__name__, static_url_path='/static', static_folder='static')

class MedicalService:
    """Serwis do zarządzania analizą danych medycznych"""
    
    def __init__(self):
        self.aggregator = None
        self.analyzer = None
    
    def get_analyzer(self):
        """Zwraca analyzer, inicjalizując go przy pierwszym użyciu"""
        if self.aggregator is None:
            self.aggregator = MedicalDataAggregator()
            self.aggregator.zaladuj_wszystkie_dane()
            self.analyzer = MedicalTrendsAnalyzer(self.aggregator)
        return self.analyzer
    
    def get_aggregator(self):
        """Zwraca aggregator, inicjalizując go przy pierwszym użyciu"""
        if self.aggregator is None:
            self.aggregator = MedicalDataAggregator()
            self.aggregator.zaladuj_wszystkie_dane()
            self.analyzer = MedicalTrendsAnalyzer(self.aggregator)
        return self.aggregator

# Globalna instancja serwisu
medical_service = MedicalService()

@app.route('/')
@app.route('/')
def index():
    """Główny kokpit MyMed z analizą pojedynczego pliku"""
    from datetime import datetime

    return render_template('index.html', current_time=datetime.now().strftime('%d.%m.%Y %H:%M'))

@app.route('/trends')
def trends():
    """Strona z analizą trendów"""
    return render_template('trends.html')

@app.route('/analysis')
@app.route('/analysis')
def analysis():
    """Strona z analizą pojedynczego pliku"""
    return render_template('analysis.html')

# Endpoint do przesyłania i analizy plików HTML
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'html'

def _przygotuj_parametry_z_ocena(wyniki):
    """Przygotowuje parametry z oceną dla odpowiedzi JSON"""
    parametry_z_oceną = []
    if wyniki.get('wyniki_do_analizy'):
        for wynik in wyniki['wyniki_do_analizy']:
            status_oceny = wynik.get('ocena', 'nieznany')
            norma_info = wynik.get('norma', {})
            
            # Specjalna obsługa parametru AKTYWNOŚĆ
            parametr_nazwa = wynik['parametr']
            if parametr_nazwa.upper() == 'AKTYWNOŚĆ' or parametr_nazwa == 'Aktywność':
                parametr_nazwa = 'PT-Aktywność'
            
            param_data = {
                'nazwa': parametr_nazwa,
                'wartosc': str(wynik['wynik']),
                'zakres': wynik.get('zakres', ''),
                'data': wynik.get('data', ''),
                'badanie': wynik.get('badanie', ''),
                'status': status_oceny,
                'status_color': _get_status_color(status_oceny),
                'norma': norma_info.get('opis', '') if isinstance(norma_info, dict) else str(norma_info),
                'interpretacja': wynik.get('opis', ''),
                'rekomendacja': wynik.get('rekomendacja', '')
            }
            parametry_z_oceną.append(param_data)
    return parametry_z_oceną

def _przygotuj_pusta_odpowiedz(filename):
    """Przygotowuje pustą odpowiedź gdy brak wyników"""
    return jsonify({
        'status': 'ok',
        'filename': filename,
        'message': 'Nie znaleziono wyników w pliku.',
        'parametry_count': 0,
        'parametry': [],
        'badania_grupowane': {},
        'sekcje_tekstowe': {},
        'opisy_procedur': {},
        'statystyki_norm': {}
    })

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analizuje pojedynczy plik HTML - pełna analiza"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Brak pliku'}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Nie wybrano pliku'}), 400
        if file and allowed_file(file.filename):
            html_content = file.read().decode('utf-8')
            
            # Wykorzystaj parser
            wyniki = parsuj_dane_medyczne(html_content)
            
            if not wyniki.get('wyniki_do_analizy') and not wyniki.get('sekcje_tekstowe') and not wyniki.get('opisy_procedur'):
                return _przygotuj_pusta_odpowiedz(file.filename)
            
            # Przygotuj parametry dla frontend
            parametry_z_oceną = _przygotuj_parametry_z_ocena(wyniki)
            parametry_count = len(parametry_z_oceną)
            
            return jsonify({
                'status': 'ok',
                'filename': file.filename,
                'parametry_count': parametry_count,
                'parametry': parametry_z_oceną,
                'badania_grupowane': wyniki.get('badania_grupowane', {}),
                'sekcje_tekstowe': wyniki.get('sekcje_tekstowe', {}),
                'opisy_procedur': wyniki.get('opisy_procedur', {}),
                'statystyki_norm': wyniki.get('statystyki_norm', {})
            })
        else:
            return jsonify({'error': 'Nieprawidłowy plik - wymagany format HTML'}), 400
    except Exception as e:
        return jsonify({'error': f'Błąd analizy: {str(e)}'}), 500

def _get_status_color(status):
    """Zwraca kolor dla statusu parametru"""
    if status == 'w_normie':
        return '#28a745'  # zielony
    elif status in ['za_wysokie', 'za_niskie']:
        return '#dc3545'  # czerwony
    else:
        return '#ffc107'  # żółty

@app.route('/api/trends/parametry', methods=['GET'])
def get_parametry_z_historia():
    """Zwraca listę parametrów z historią dla dropdowna"""
    try:
        analyzer = medical_service.get_analyzer()
        aggregator = medical_service.get_aggregator()
        parametry = aggregator.get_parametry_z_historia(min_punktow=3)
        
        # Dodaj informacje o liczbie pomiarów
        parametry_info = []
        for parametr in parametry:
            historia = aggregator.get_historia_parametru(parametr)
            liczba_numeryczna = sum(1 for h in historia if h.wartosc_numeryczna is not None)
            if liczba_numeryczna >= 3:
                parametry_info.append({
                    'nazwa': parametr,
                    'liczba_pomiarow': len(historia),
                    'liczba_numeryczna': liczba_numeryczna
                })
        
        # Sortuj według liczby pomiarów
        parametry_info.sort(key=lambda x: x['liczba_numeryczna'], reverse=True)
        
        return jsonify({
            'status': 'ok',
            'parametry': parametry_info
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trends/wykres/<parametr>', methods=['GET'])
def get_wykres_data(parametr):
    """Zwraca dane dla wykresu określonego parametru"""
    try:
        analyzer = medical_service.get_analyzer()
        dane_wykresu = analyzer.generuj_dane_dla_wykresu(parametr)
        
        if not dane_wykresu:
            return jsonify({'error': 'Brak danych dla tego parametru'}), 404
        
        return jsonify({
            'status': 'ok',
            'data': dane_wykresu
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trends/analiza/<parametr>', methods=['GET'])
def get_analiza_trendu(parametr):
    """Zwraca szczegółową analizę trendu dla parametru"""
    try:
        analyzer = medical_service.get_analyzer()
        analiza = analyzer.analiza_trendu_parametru(parametr)
        
        if not analiza:
            return jsonify({'error': 'Brak wystarczających danych dla analizy'}), 404
        
        # Konwertuj dataclass do dict
        analiza_dict = {
            'parametr': analiza.parametr,
            'liczba_punktow': analiza.liczba_punktow,
            'okres_dni': analiza.okres_dni,
            'trend_kierunek': analiza.trend_kierunek,
            'zmiana_calkowita': analiza.zmiana_calkowita,
            'zmiana_procent': analiza.zmiana_procent,
            'wspolczynnik_korelacji': analiza.wspolczynnik_korelacji,
            'wartosci_w_normie_procent': analiza.wartosci_w_normie_procent,
            'ostatni_status': analiza.ostatni_status,
            'przewidywana_wartosc_30dni': analiza.przewidywana_wartosc_30dni
        }
        
        return jsonify({
            'status': 'ok',
            'analiza': analiza_dict
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/problematyczne', methods=['GET'])
@app.route('/problematyczne', methods=['GET'])
def problematyczne():
    """Strona z parametrami wymagającymi uwagi"""
    try:
        analyzer = medical_service.get_analyzer()
        problematyczne_data = analyzer.znajdz_parametry_problematyczne()
        problematyczne_json = []
        for p in problematyczne_data:
            analiza = p['analiza'];
            problematyczne_json.append({
                'parametr': p['parametr'],
                'problemy': p['problemy'],
                'priorytet': p['priorytet'],
                'analiza': {
                    'trend_kierunek': analiza.trend_kierunek,
                    'zmiana_procent': analiza.zmiana_procent,
                    'wartosci_w_normie_procent': analiza.wartosci_w_normie_procent,
                    'ostatni_status': analiza.ostatni_status,
                    'liczba_punktow': analiza.liczba_punktow,
                    'okres_dni': analiza.okres_dni
                }
            })
        return render_template('problematyczne.html', problematyczne=problematyczne_json)
    except Exception as e:
        return f'<p>Błąd: {str(e)}</p>'

if __name__ == '__main__':
    app.run(debug=False, port=5001, host='0.0.0.0')