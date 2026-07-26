from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
import json
try:
    from backend.parser import parsuj_dane_medyczne
except ImportError:
    from parser import parsuj_dane_medyczne

try:
    from backend.medical_norms import MedicalNormsAnalyzer, NORMY_REFERENCYJNE
except ImportError:
    from medical_norms import MedicalNormsAnalyzer, NORMY_REFERENCYJNE

try:
    from backend.medical_aggregator import MedicalDataAggregator
except ImportError:
    from medical_aggregator import MedicalDataAggregator

try:
    from backend.medical_trends import MedicalTrendsAnalyzer
except ImportError:
    from medical_trends import MedicalTrendsAnalyzer

app = Flask(__name__, static_url_path='/static', static_folder='static')

class MedicalService:
    """Serwis do zarządzania analizą danych medycznych"""
    
    def __init__(self):
        self.aggregator = None
        self.analyzer = None
        self._data_loaded = False
        self._current_htmls_dir = None
    
    def _ensure_data_loaded(self):
        """Zapewnia, że dane są załadowane"""
        # Wczytaj aktualne ustawienia katalogu
        settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
        htmls_dir = '/home/vaari/.htmls'  # domyślny
        try:
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
                    htmls_dir = settings.get('htmls_directory', htmls_dir)
        except Exception as e:
            print(f"Uwaga: Nie można wczytać ustawień: {e}")
        
        # Sprawdź czy katalog się zmienił
        if not self._data_loaded or self._current_htmls_dir != htmls_dir:
            print(f"Ładowanie danych medycznych z katalogu: {htmls_dir}")
            
            self.aggregator = MedicalDataAggregator(htmls_directory=htmls_dir)
            self.aggregator.zaladuj_wszystkie_dane()
            self.analyzer = MedicalTrendsAnalyzer(self.aggregator)
            print(f"Załadowano dane dla {len(self.aggregator.historia_parametrow)} parametrów z katalogu: {htmls_dir}")
            self._data_loaded = True
            self._current_htmls_dir = htmls_dir
    
    def get_analyzer(self):
        """Zwraca analyzer"""
        self._ensure_data_loaded()
        return self.analyzer
    
    def get_aggregator(self):
        """Zwraca aggregator"""
        self._ensure_data_loaded()
        return self.aggregator
    
    def reload_data(self):
        """Przeładowuje dane z aktualnych ustawień"""
        print("Wymuszanie przeładowania danych...")
        self._data_loaded = False
        self._current_htmls_dir = None
        self._ensure_data_loaded()

# Globalna instancja serwisu
medical_service = MedicalService()

@app.route('/')
@app.route('/')
def index():
    """Główny kokpit MyMed z analizą pojedynczego pliku"""
    from datetime import datetime

    kokpit_html = """
<!DOCTYPE html>
<html lang=\"pl\">
<head>
    <meta charset=\"UTF-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>MyMed - System Analizy Trendów Medycznych</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            text-align: center;
            margin-bottom: 40px;
            color: white;
        }

        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }

        .cards-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 25px;
            margin-bottom: 40px;
        }

        .card {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            cursor: pointer;
            position: relative;
            overflow: hidden;
        }

        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.2);
        }

        .card-icon {
            font-size: 3em;
            margin-bottom: 15px;
            display: block;
        }

        .card h3 {
            margin-bottom: 15px;
            color: #333;
            font-size: 1.4em;
        }

        .card p {
            margin-bottom: 20px;
            color: #666;
            line-height: 1.6;
        }

        .card-action {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s ease;
            width: 100%;
        }

        .card-action:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }

        .upload-section {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }

        .upload-section h3 {
            margin-bottom: 20px;
            color: #333;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        #upload-form {
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }

        #upload-form input[type=\"file\"] {
            flex: 1;
            min-width: 200px;
            padding: 12px;
            border: 2px dashed #667eea;
            border-radius: 8px;
            background: #f8f9fa;
        }

        #upload-form button {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s ease;
        }

        #upload-form button:hover {
            transform: scale(1.05);
        }

        #result {
            margin-top: 20px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            display: none;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            border-radius: 12px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }

        .stat-number {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 5px;
        }

        .stat-label {
            color: #666;
            font-weight: 500;
        }

        .status-bar {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 25px;
            padding: 15px 25px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: white;
        }

        .status-item {
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .status-indicator {
            width: 10px;
            height: 10px;
            background: #4CAF50;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 15px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class=\"container\">
        <div class=\"header\">
            <h1>🏥 MyMed</h1>
            <p>Zaawansowany System Analizy Trendów Medycznych</p>
        </div>

        <div class=\"cards-grid\">
            <div class=\"card\" onclick=\"window.location.href='/trends'\">
                <div class=\"card-icon\">📈</div>
                <h3>Wykresy i analizy</h3>
                <p>Przeglądaj wykresy, analizuj trendy zdrowotne i generuj raporty z wizualizacjami.</p>
                <button class=\"card-action\">Wykresy i analizy</button>
            </div>

            <div class=\"card\">
                <div class=\"card-icon\">📄</div>
                <div class=\"upload-section\">
                    <h3>📄 Analiza Pojedynczego Pliku</h3>
                    <p>Prześlij plik HTML z wynikami badań i otrzymaj natychmiastową analizę z wykresami i interpretacją.</p>
                    <form id=\"upload-form\" enctype=\"multipart/form-data\">
                        <input type=\"file\" name=\"file\" accept=\".html\" required>
                        <button type=\"submit\">Przeanalizuj</button>
                    </form>
                    <div class=\"loading\" id=\"loading\">
                        <div class=\"spinner\"></div>
                        <p>Analizuję plik...</p>
                    </div>
                    <div id=\"result\"></div>
                </div>
            </div>

            <div class=\"card\" onclick=\"window.location.href='/settings'\">
                <div class=\"card-icon\">⚙️</div>
                <h3>Ustawienia</h3>
                <p>Skonfiguruj katalog z plikami HTML i inne ustawienia aplikacji.</p>
                <button class=\"card-action\">Otwórz ustawienia</button>
            </div>
        </div>

        <div class=\"stats\">
            <div class=\"stat-card\">
                <div class=\"stat-number\" id=\"filesCount\">-</div>
                <div class=\"stat-label\">Pliki HTML</div>
            </div>
            <div class=\"stat-card\">
                <div class=\"stat-number\" id=\"parametersCount\">-</div>
                <div class=\"stat-label\">Parametry</div>
            </div>
            <div class=\"stat-card\">
                <div class=\"stat-number\" id=\"trendsCount\">-</div>
                <div class=\"stat-label\">Aktywne Trendy</div>
            </div>
            <div class=\"stat-card\">
                <div class=\"stat-number\" id=\"alertsCount\">-</div>
                <div class=\"stat-label\">Alerty</div>
            </div>
        </div>

        <div class=\"status-bar\">
            <div class=\"status-item\">
                <div class=\"status-indicator\"></div>
                <span>Serwer aktywny</span>
            </div>
            <div class=\"status-item\">
                <span>🕒 Ostatnia aktualizacja: """ + datetime.now().strftime('%d.%m.%Y %H:%M') + """</span>
            </div>
        </div>
    </div>

    <script>
        // Ładowanie statystyk
        async function loadStats() {
            try {
                const response = await fetch('/api/trends/parametry');
                const data = await response.json();
                
                // Pobierz liczbę plików HTML
                const filesResponse = await fetch('/api/files/count');
                const filesData = await filesResponse.json();

                document.getElementById('parametersCount').textContent = data.parametry ? data.parametry.length : '0';
                document.getElementById('trendsCount').textContent = data.parametry ? data.parametry.filter(p => p.liczba_pomiarow > 5).length : '0';
                document.getElementById('filesCount').textContent = filesData.count || '0';
                document.getElementById('alertsCount').textContent = data.parametry ? data.parametry.filter(p => p.liczba_pomiarow < 3).length : '0';
            } catch (error) {
                console.error('Błąd ładowania statystyk:', error);
            }
        }

        // Upload form handler
        document.getElementById('upload-form').addEventListener('submit', async function(e) {
            e.preventDefault();

            const formData = new FormData(this);
            const loading = document.getElementById('loading');
            const result = document.getElementById('result');

            loading.style.display = 'block';
            result.style.display = 'none';

            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                loading.style.display = 'none';
                result.style.display = 'block';

                if (data.error) {
                    result.innerHTML = `<div style=\"color: red;\"><strong>Błąd:</strong> ${data.error}</div>`;
                } else {
                    // Zapisz dane analizy w sessionStorage i przekieruj w tej samej karcie
                    sessionStorage.setItem('analysisData', JSON.stringify(data));

                    // Przekieruj w tej samej karcie
                    window.location.href = '/analysis';

                                        // Pokaż komunikat sukcesu
                    result.innerHTML = `<div style=\"color: green;\"><strong>Sukces!</strong> Przekierowanie do analizy...</div>`;
                }
            } catch (error) {
                loading.style.display = 'none';
                result.style.display = 'block';
                result.innerHTML = `<div style=\"color: red;\"><strong>Błąd sieci:</strong> ${error.message}</div>`;
            }
        });

        // Load stats on page load
        loadStats();
    </script>
</body>
</html>
"""
    return kokpit_html

@app.route('/trends')
def trends():
    """Strona z analizą trendów, uwzględniająca badania krwi i moczu."""
    return render_template('trends.html')

@app.route('/analysis')
@app.route('/analysis')
def oanalysis():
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
                'message': f'Pomyślnie przeanalizowano plik {file.filename}',
                'filename': file.filename,
                'parametry_count': parametry_count,
                'parametry': parametry_z_oceną,
                'badania_grupowane': wyniki.get('badania_grupowane', {}),
                'sekcje_tekstowe': wyniki.get('sekcje_tekstowe', {}),
                'opisy_procedur': wyniki.get('opisy_procedur', {}),
                'statystyki_norm': wyniki.get('statystyki_norm', {}),
                'leki': wyniki.get('leki', [])
            })
        else:
            return jsonify({'error': 'Nieprawidłowy plik - wymagany format HTML'}), 400
    except Exception as e:
        return jsonify({'error': f'Błąd analizy: {str(e)}'}), 500

def _get_status_color(status):
    """Zwraca kolor dla statusu parametru"""
    if status == 'norma':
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
        aggregator = medical_service.aggregator
        parametry = aggregator.get_parametry_z_historia(min_punktow=3)
        
        # Dodaj informacje o liczbie pomiarów
        parametry_info = []
        for parametr in parametry:
            historia = aggregator.get_historia_parametru(parametr)
            liczba_numeryczna = sum(1 for h in historia if h.wartosc_numeryczna is not None)
            if liczba_numeryczna >= 3:
                # Pobierz opis z norm referencyjnych - użyj znormalizowanej nazwy
                norms_analyzer = MedicalNormsAnalyzer()
                nazwa_znormalizowana = norms_analyzer.znormalizuj_nazwe_parametru(parametr)
                opis = NORMY_REFERENCYJNE.get(nazwa_znormalizowana, {}).get('opis', parametr)
                parametry_info.append({
                    'nazwa': parametr,
                    'opis': opis,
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
    with open('mymed_debug.log', 'a') as f:
        f.write(f"[DEBUG] get_wykres_data wywołany z parametrem: '{parametr}'\n")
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

@app.route('/settings')
def settings_page():
    """Strona ustawień aplikacji"""
    return render_template('settings.html')

@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    """API dla ustawień aplikacji"""
    if request.method == 'POST':
        data = request.get_json()
        htmls_dir = data.get('htmls_directory', '/home/vaari/.htmls')
        
        # Zapisz ustawienia w pliku
        settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
        try:
            with open(settings_file, 'w') as f:
                json.dump({'htmls_directory': htmls_dir}, f)
            return jsonify({'status': 'ok', 'message': 'Ustawienia zapisane'})
        except Exception as e:
            return jsonify({'error': f'Błąd zapisu: {str(e)}'}), 500
    
    # GET - pobierz ustawienia
    settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
    try:
        if os.path.exists(settings_file):
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        else:
            settings = {'htmls_directory': '/home/vaari/.htmls'}
        return jsonify(settings)
    except Exception as e:
        return jsonify({'error': f'Błąd odczytu: {str(e)}'}), 500

@app.route('/api/reload-data', methods=['POST'])
def reload_data():
    """Przeładowuje dane z aktualnych ustawień"""
    try:
        medical_service.reload_data()
        return jsonify({'status': 'ok', 'message': 'Dane zostały przeładowane'})
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/files/count', methods=['GET'])
def get_files_count():
    """Zwraca liczbę plików HTML w katalogu ustawień"""
    try:
        # Pobierz aktualny katalog z ustawień
        settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
        htmls_dir = '/home/vaari/.htmls'  # domyślny
        
        try:
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
                    htmls_dir = settings.get('htmls_directory', htmls_dir)
        except Exception as e:
            pass
        
        # Policz pliki HTML w katalogu
        if os.path.exists(htmls_dir) and os.path.isdir(htmls_dir):
            html_files = [f for f in os.listdir(htmls_dir) if f.lower().endswith('.html')]
            count = len(html_files)
        else:
            count = 0
        
        return jsonify({
            'status': 'ok',
            'count': count,
            'directory': htmls_dir
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/directories', methods=['GET'])
def get_directories():
    """Zwraca listę katalogów w systemie plików"""
    import os
    from pathlib import Path

    try:
        path = request.args.get('path', None)

        if path:
            # Zwróć zawartość konkretnego katalogu
            if not os.path.exists(path) or not os.path.isdir(path):
                return jsonify({
                    'status': 'error',
                    'error': 'Katalog nie istnieje lub nie jest katalogiem'
                }), 404

            try:
                items = os.listdir(path)
            except PermissionError:
                return jsonify({
                    'status': 'error',
                    'error': 'Brak uprawnień do odczytu katalogu'
                }), 403

            directories = []
            for item in sorted(items):
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path):
                    directories.append({
                        'name': item,
                        'path': item_path,
                        'type': 'directory',
                        'has_children': True  # Zakładamy, że ma dzieci - sprawdzimy przy rozwijaniu
                    })

            return jsonify({
                'status': 'ok',
                'path': path,
                'parent_path': str(Path(path).parent) if path != '/' else None,
                'directories': directories
            })

        else:
            # Zwróć podstawowe katalogi startowe
            common_dirs = [
                {'path': '/home/vaari', 'name': 'Katalog domowy', 'type': 'directory', 'has_children': True},
                {'path': '/home/vaari/Documents', 'name': 'Documents', 'type': 'directory', 'has_children': True},
                {'path': '/home/vaari/Downloads', 'name': 'Downloads', 'type': 'directory', 'has_children': True},
                {'path': '/home/vaari/Desktop', 'name': 'Desktop', 'type': 'directory', 'has_children': True},
                {'path': '/tmp', 'name': 'tmp', 'type': 'directory', 'has_children': True},
            ]

            # Sprawdź które katalogi istnieją
            existing_dirs = []
            for dir_info in common_dirs:
                if os.path.exists(dir_info['path']) and os.path.isdir(dir_info['path']):
                    # Sprawdź czy użytkownik ma dostęp do odczytu
                    try:
                        os.listdir(dir_info['path'])
                        existing_dirs.append(dir_info)
                    except PermissionError:
                        pass

            return jsonify({
                'status': 'ok',
                'path': None,
                'parent_path': None,
                'directories': existing_dirs
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(port=5001, host='0.0.0.0', debug=False)