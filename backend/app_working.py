from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from parser import parsuj_dane_medyczne
from medical_norms import MedicalNormsAnalyzer
from medical_aggregator import MedicalDataAggregator
from medical_trends import MedicalTrendsAnalyzer

app = Flask(__name__)

# Globalne instancje - zostaną załadowane przy pierwszym użyciu
aggregator = None
analyzer = None

def init_global_analyzer():
    """Inicjalizuj globalny analyzer trendów przy pierwszym użyciu"""
    global aggregator, trends_analyzer
    if aggregator is None:
        aggregator = MedicalDataAggregator()
        aggregator.zaladuj_wszystkie_dane()
        trends_analyzer = MedicalTrendsAnalyzer(aggregator)
    return trends_analyzer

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
    <div class=\"container\">\n        <div class=\"header\">\n            <h1>🏥 MyMed</h1>\n            <p>Zaawansowany System Analizy Trendów Medycznych</p>\n        </div>\n        \n        <div class=\"cards-grid\">\n            <div class=\"card\" onclick=\"window.location.href='/trends'\">\n                <div class=\"card-icon\">📈</div>\n                <h3>Wykresy i analizy</h3>\n                <p>Przeglądaj wykresy, analizuj trendy zdrowotne i generuj raporty z wizualizacjami.</p>\n                <button class=\"card-action\">Wykresy i analizy</button>\n            </div>\n            \n            <div class=\"card\">\n                <div class=\"card-icon\">📄</div>\n                <div class=\"upload-section\">\n                    <h3>📄 Analiza Pojedynczego Pliku</h3>\n                    <p>Prześlij plik HTML z wynikami badań i otrzymaj natychmiastową analizę z wykresami i interpretacją.</p>\n                    <form id=\"upload-form\" enctype=\"multipart/form-data\">\n                        <input type=\"file\" name=\"file\" accept=\".html\" required>\n                        <button type=\"submit\">Przeanalizuj</button>\n                    </form>\n                    <div class=\"loading\" id=\"loading\">\n                        <div class=\"spinner\"></div>\n                        <p>Analizuję plik...</p>\n                    </div>\n                    <div id=\"result\"></div>\n                </div>\n            </div>\n            \n            <div class=\"card\" onclick=\"window.location.href='/problematyczne'\">\n                <div class=\"card-icon\">⚠️</div>\n                <h3>Parametry wymagające uwagi</h3>\n                <p>Sprawdź parametry, które mogą wymagać dodatkowej uwagi lub interwencji.</p>\n                <button class=\"card-action\">Zobacz parametry</button>\n            </div>\n        </div>\n        \n        <div class=\"stats\">\n            <div class=\"stat-card\">\n                <div class=\"stat-number\" id=\"filesCount\">-</div>\n                <div class=\"stat-label\">Pliki HTML</div>\n            </div>\n            <div class=\"stat-card\">\n                <div class=\"stat-number\" id=\"parametersCount\">-</div>\n                <div class=\"stat-label\">Parametry</div>\n            </div>\n            <div class=\"stat-card\">\n                <div class=\"stat-number\" id=\"trendsCount\">-</div>\n                <div class=\"stat-label\">Aktywne Trendy</div>\n            </div>\n            <div class=\"stat-card\">\n                <div class=\"stat-number\" id=\"alertsCount\">-</div>\n                <div class=\"stat-label\">Alerty</div>\n            </div>\n        </div>\n        \n        <div class=\"status-bar\">\n            <div class=\"status-item\">\n                <div class=\"status-indicator\"></div>\n                <span>Serwer aktywny</span>\n            </div>\n            <div class=\"status-item\">\n                <span>🕒 Ostatnia aktualizacja: """ + datetime.now().strftime('%d.%m.%Y %H:%M') + """</span>\n            </div>\n        </div>\n    </div>\n    \n    <script>\n        // Ładowanie statystyk\n        async function loadStats() {\n            try {\n                const response = await fetch('/api/trends/parametry');\n                const data = await response.json();\n                \n                document.getElementById('parametersCount').textContent = data.parametry ? data.parametry.length : '0';\n                document.getElementById('trendsCount').textContent = data.parametry ? data.parametry.filter(p => p.liczba_pomiarow > 5).length : '0';\n                document.getElementById('filesCount').textContent = '11';\n                document.getElementById('alertsCount').textContent = data.parametry ? data.parametry.filter(p => p.liczba_pomiarow < 3).length : '0';\n            } catch (error) {\n                console.error('Błąd ładowania statystyk:', error);\n            }\n        }\n        \n        // Upload form handler\n        document.getElementById('upload-form').addEventListener('submit', async function(e) {\n            e.preventDefault();\n            \n            const formData = new FormData(this);\n            const loading = document.getElementById('loading');\n            const result = document.getElementById('result');\n            \n            loading.style.display = 'block';\n            result.style.display = 'none';\n            \n            try {\n                const response = await fetch('/analyze', {\n                    method: 'POST',\n                    body: formData\n                });\n                \n                const data = await response.json();\n                \n                loading.style.display = 'none';\n                result.style.display = 'block';\n                \n                if (data.error) {\n                    result.innerHTML = `<div style=\\"color: red;\\"><strong>Błąd:</strong> ${data.error}</div>`;\n                } else {\n                    // Zapisz dane analizy w sessionStorage dla nowej karty\n                    sessionStorage.setItem('analysisData', JSON.stringify(data));\n                    \n                    // Otwórz analizę w nowej karcie\n                    window.open('/analysis', '_blank');\n                    \n                                        // Pokaż komunikat sukcesu\n                    result.innerHTML = `<div style=\\"color: green;\\"><strong>Sukces!</strong> Analiza pliku ${data.filename} została otwarta w nowej karcie.</div>`;\n                }\n            } catch (error) {\n                loading.style.display = 'none';\n                result.style.display = 'block';\n                result.innerHTML = `<div style=\\"color: red;\\"><strong>Błąd sieci:</strong> ${error.message}</div>`;\n            }\n        });\n        \n        // Load stats on page load\n        loadStats();\n    </script>\n</body>\n</html>\n"""
    return kokpit_html

@app.route('/trends')
def trends():
    """Strona z analizą trendów"""
    return render_template('trends.html')

@app.route('/analysis')
def analysis():
    """Strona z analizą pojedynczego pliku"""
    analysis_html = """
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MyMed - Analiza Pliku</title>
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
        
        .header {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px 0;
            color: white;
            text-align: center;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .analysis-content {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin: 20px 0;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        
        .param-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        
        .param-table th, .param-table td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        
        .param-table th {
            background: #f8f9fa;
            font-weight: 600;
        }
        
        .param-table tr:nth-child(even) {
            background: #f8f9fa;
        }
        
        .status-normal { color: #28a745; font-weight: normal; }
    .status-high { color: #dc3545; font-weight: normal; }
    .status-low { color: #007bff; font-weight: normal; }
        
        .procedure-card {
            margin: 15px 0;
            padding: 15px;
            border-left: 4px solid #007bff;
            background: #f8f9fa;
            border-radius: 5px;
        }
        
        .section-card {
            margin: 15px 0;
            padding: 15px;
            border-left: 4px solid #28a745;
            background: #f8fff8;
            border-radius: 5px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .stat-card {
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            color: white;
            font-weight: bold;
        }
        
        .stat-normal { background: #28a745; }
        .stat-high { background: #dc3545; }
    .stat-low { background: #007bff; }
    .stat-info { background: #6c757d; }
        
        .content-header {
            .info-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
                gap: 24px;
                margin-bottom: 24px;
            }
            background: #495057;
            color: white;
            padding: 10px 15px;
            margin: 0 -15px 15px -15px;
            border-radius: 5px 5px 0 0;
            font-weight: bold;
            font-size: 18px;
        }
        
        .test-header {
            background: #495057;
            color: white;
            padding: 12px 15px;
            margin: 0 0 10px 0;
            border-radius: 5px;
            font-weight: bold;
            font-size: 16px;
        }
        
        .param-row {
            transition: background-color 0.2s;
        }
        
        .param-row:hover {
            background-color: #f8f9fa;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 MyMed - Analiza Medyczna</h1>
        <p>Szczegółowa analiza parametrów laboratoryjnych</p>
    </div>
    
    <div class="container">
        <div class="analysis-content" id="analysisContent">
            <div style="text-align: center; padding: 50px;">
                <div style="font-size: 48px; margin-bottom: 20px;">⏳</div>
                <h3>Ładowanie analizy...</h3>
                <p>Proszę czekać, ładujemy dane z sessionStorage</p>
            </div>
        </div>
    </div>

    <script>
        // Załaduj dane z sessionStorage
        window.onload = function() {
            const analysisData = sessionStorage.getItem('analysisData');
            
            if (!analysisData) {
                document.getElementById('analysisContent').innerHTML = `
                    <div style="text-align: center; padding: 50px; color: #dc3545;">
                        <div style="font-size: 48px; margin-bottom: 20px;">❌</div>
                        <h3>Brak danych analizy</h3>
                        <p>Nie znaleziono danych analizy. Proszę wrócić do strony głównej i ponownie przesłać plik.</p>
                        <a href="/" style="color: #007bff; text-decoration: none; font-weight: bold;">← Powrót do kokpitu</a>
                    </div>
                `;
                return;
            }
            
            try {
                const data = JSON.parse(analysisData);
                displayAnalysis(data);
            } catch (error) {
                document.getElementById('analysisContent').innerHTML = `
                    <div style="text-align: center; padding: 50px; color: #dc3545;">
                        <div style="font-size: 48px; margin-bottom: 20px;">❌</div>
                        <h3>Błąd ładowania danych</h3>
                        <p>Nie udało się załadować danych analizy: ${error.message}</p>
                        <a href="/" style="color: #007bff; text-decoration: none; font-weight: bold;">← Powrót do kokpitu</a>
                    </div>
                `;
            }
        };
        
        function displayAnalysis(data) {
            let html = `
                <h2 style="font-size:2.2em; margin-bottom: 24px;">📋 Analiza dokumentu: ${data.filename}</h2>
                <p style="font-size:1.3em; font-weight:bold; margin-bottom: 32px; margin-top: 18px;">Znalezionych parametrów: <span style='font-size:1.4em; color:#667eea;'>${data.parametry_count}</span></p>
            `;
            
            // Statystyki norm
            if (data.statystyki_norm) {
                html += '<h3>📈 Podsumowanie statystyk</h3>';
                html += '<div class="stats-grid">';
                html += `<div class="stat-card stat-normal">W normie<br><strong>${data.statystyki_norm.norma || 0}</strong></div>`;
                html += `<div class="stat-card stat-high">Za wysokie<br><strong>${data.statystyki_norm.za_wysokie || 0}</strong></div>`;
                html += `<div class="stat-card stat-low">Za niskie<br><strong>${data.statystyki_norm.za_niskie || 0}</strong></div>`;
                html += `<div class="stat-card stat-info">Razem<br><strong>${data.statystyki_norm.total || 0}</strong></div>`;
                html += '</div>';
            }
            
            if (data.parametry && data.parametry.length > 0) {
                // Grupuj parametry według badań
                const grupy = {};
                data.parametry.forEach(param => {
                    const grupa = param.grupa_badania || 'Wyniki badań laboratoryjnych';
                    if (!grupy[grupa]) grupy[grupa] = [];
                    grupy[grupa].push(param);
                });
                // Pasek z grupami
                html += '<div class="status-bar" style="margin-bottom: 30px;">';
                Object.entries(grupy).forEach(([grupa, parametry]) => {
                    html += `<div class="status-item"><span style="font-weight:bold;">${grupa === 'Wyniki badań laboratoryjnych' ? '🧪 Wyniki badań laboratoryjnych' : grupa}</span> (${parametry.length})</div>`;
                });
                html += '</div>';
                // Wyświetl tylko sekcję Wyniki badań laboratoryjnych jako nagłówek
                if (grupy['Wyniki badań laboratoryjnych']) {
                    const count = grupy['Wyniki badań laboratoryjnych'].length;
                    html += `<div style="font-size:1.6em; font-weight:bold; margin-top:38px; margin-bottom:22px; color:#222;">🧪 Wyniki badań laboratoryjnych (${count})</div>`;
                    html += '<div style="margin-bottom: 25px;">';
                    html += '<table class="param-table">';
                    html += '<thead><tr>';
                    html += '<th>Parametr</th><th>Wartość</th><th>Zakres</th><th>Status</th><th>Data</th>';
                    html += '</tr></thead><tbody>';
                    grupy['Wyniki badań laboratoryjnych'].forEach(param => {
                        let statusClass = 'status-low';
                        if (param.status === 'norma') statusClass = 'status-normal';
                        else if (param.status === 'za_wysokie') statusClass = 'status-high';
                        else if (param.status === 'za_niskie') statusClass = 'status-low';
                        else if (param.status === 'razem') statusClass = 'stat-info';
                        let statusText = param.status.replace(/_/g, ' ');
                        if (statusText === 'za wysokie') statusText = 'za wysoka';
                        if (statusText === 'za niskie') statusText = 'za niska';
                        html += '<tr class="param-row">';
                        html += `<td><strong>${param.nazwa}</strong>`;
                        if (param.interpretacja) {
                            html += `<div style='font-size:0.9em; color:#555; margin-top:4px;'><strong>Interpretacja:</strong> ${param.interpretacja}</div>`;
                        }
                        html += '</td>';
                        html += `<td>${param.wartosc}</td>`;
                        html += `<td>${param.zakres || '-'}</td>`;
                        html += `<td class="${statusClass}">${statusText}</td>`;
                        html += `<td>${param.data || '-'}</td>`;
                        html += '</tr>';
                        if (param.rekomendacja) {
                            html += '<tr style="background: #f9f9f9;">';
                            html += `<td colspan="5" style="font-size: 0.9em; padding: 8px;">`;
                            html += `<strong>Rekomendacja:</strong> ${param.rekomendacja}`;
                            html += '</td></tr>';
                        }
                    });
                    html += '</tbody></table></div>';
                }
                // Pozostałe grupy (np. inne badania) pozostają bez zmian
                Object.entries(grupy).forEach(([grupa, parametry]) => {
                    if (grupa === 'Wyniki badań laboratoryjnych') return;
                    html += '<div style="margin-bottom: 25px;">';
                    html += `<div class="test-header">${grupa}</div>`;
                    html += '<table class="param-table">';
                    html += '<thead><tr>';
                    html += '<th>Parametr</th><th>Wartość</th><th>Zakres</th><th>Status</th><th>Data</th>';
                    html += '</tr></thead><tbody>';
                    parametry.forEach(param => {
                        let statusClass = 'status-low';
                        if (param.status === 'norma') statusClass = 'status-normal';
                        else if (param.status === 'za_wysokie') statusClass = 'status-high';
                        else if (param.status === 'za_niskie') statusClass = 'status-low';
                        else if (param.status === 'razem') statusClass = 'stat-info';
                        let statusText = param.status.replace(/_/g, ' ');
                        if (statusText === 'za wysokie') statusText = 'za wysoka';
                        if (statusText === 'za niskie') statusText = 'za niska';
                        html += '<tr class="param-row">';
                        html += `<td><strong>${param.nazwa}</strong>`;
                        if (param.interpretacja) {
                            html += `<div style='font-size:0.9em; color:#555; margin-top:4px;'><strong>Interpretacja:</strong> ${param.interpretacja}</div>`;
                        }
                        html += '</td>';
                        html += `<td>${param.wartosc}</td>`;
                        html += `<td>${param.zakres || '-'}</td>`;
                        html += `<td class="${statusClass}">${statusText}</td>`;
                        html += `<td>${param.data || '-'}</td>`;
                        html += '</tr>';
                        if (param.rekomendacja) {
                            html += '<tr style="background: #f9f9f9;">';
                            html += `<td colspan="5" style="font-size: 0.9em; padding: 8px;">`;
                            html += `<strong>Rekomendacja:</strong> ${param.rekomendacja}`;
                            html += '</td></tr>';
                        }
                    });
                    html += '</tbody></table></div>';
                });
            }
            
            // Badania i zabiegi
            if (data.opisy_procedur && Object.keys(data.opisy_procedur).length > 0) {
                html += '<h3>🏥 Badania i zabiegi</h3>';
                for (const [procedura, opis] of Object.entries(data.opisy_procedur)) {
                    html += `<div class="procedure-card">`;
                    html += `<h4>${procedura}</h4>`;
                    html += `<p style="white-space: pre-wrap;">${opis}</p>`;
                    html += `</div>`;
                }
            }
            
            // Sekcje tekstowe
            if (data.sekcje_tekstowe && Object.keys(data.sekcje_tekstowe).length > 0) {
                html += '<h3>📝 Dodatkowe informacje</h3>';
                // Lista sekcji w preferowanej kolejności
                const preferowane = [
                    'Epikryza',
                    'Konsultacje',
                    'Podane leki',
                    'Procedury',
                    'Pobyty na oddziałach',
                    'Rozpoznania',
                    'Zalecenia'
                ];
                // Wyświetl w gridzie
                html += '<div class="info-grid">';
                // Najpierw preferowane sekcje
                preferowane.forEach(sekcja => {
                    const tekst = data.sekcje_tekstowe[sekcja];
                    if (tekst && tekst.trim()) {
                        html += `<div class="section-card">`;
                        html += `<div class="content-header">${sekcja}</div>`;
                        html += `<p style="white-space: pre-wrap;">${tekst}</p>`;
                        html += `</div>`;
                    }
                });
                // Pozostałe sekcje (niepowtarzające się)
                Object.entries(data.sekcje_tekstowe).forEach(([sekcja, tekst]) => {
                    if (preferowane.includes(sekcja)) return;
                    if (tekst && tekst.trim()) {
                        html += `<div class="section-card">`;
                        html += `<div class="content-header">${sekcja}</div>`;
                        html += `<p style="white-space: pre-wrap;">${tekst}</p>`;
                        html += `</div>`;
                    }
                });
                html += '</div>';
            }
            
            html += '<div style="text-align: center; margin-top: 30px;">';
            html += '<a href="/" style="background: #667eea; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">← Powrót do kokpitu</a>';
            html += '</div>';
            
            document.getElementById('analysisContent').innerHTML = html;
        }
    </script>
</body>
</html>
    """
    return analysis_html

# Endpoint do przesyłania i analizy plików HTML
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'html'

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
            
            # Wykorzystuj parser
            wyniki = parsuj_dane_medyczne(html_content)
            
            if not wyniki.get('wyniki_do_analizy') and not wyniki.get('sekcje_tekstowe') and not wyniki.get('opisy_procedur'):
                return jsonify({
                    'status': 'ok',
                    'filename': file.filename,
                    'message': 'Nie znaleziono wyników w pliku.',
                    'parametry_count': 0,
                    'parametry': [],
                    'badania_grupowane': {},
                    'sekcje_tekstowe': {},
                    'opisy_procedur': {},
                    'statystyki_norm': {}
                })
            
            # Przygotuj parametry dla frontend
            parametry_z_oceną = []
            if wyniki.get('wyniki_do_analizy'):
                for wynik in wyniki['wyniki_do_analizy']:
                    # wynik.get('ocena') to string ('za_niskie', 'norma', etc), nie słownik
                    status_oceny = wynik.get('ocena', 'nieznany')
                    norma_info = wynik.get('norma', {});
                    
                    param_data = {
                        'nazwa': wynik['parametr'],
                        'wartosc': str(wynik['wynik']),
                        'zakres': wynik.get('zakres', ''),
                        'data': wynik.get('data', ''),
                        'badanie': wynik.get('badanie', ''),
                        'status': status_oceny,
                        'status_color': _get_status_color(status_oceny),
                        'norma': norma_info.get('opis', '') if isinstance(norma_info, dict) else str(norma_info),
                        'interpretacja': wynik.get('opis', ''),
                        'rekomendacja': wynik.get('rekomendacja', '')
                    };
                    parametry_z_oceną.append(param_data);
            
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
        analyzer = init_global_analyzer()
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
        analyzer = init_global_analyzer()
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
        analyzer = init_global_analyzer()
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
def problematyczne():
    """Strona z parametrami wymagającymi uwagi"""
    try:
        analyzer = init_global_analyzer()
        problematyczne = analyzer.znajdz_parametry_problematyczne()
        problematyczne_json = []
        for p in problematyczne:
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
        # HTML z estetyką aplikacji
        html = '''<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Parametry wymagające uwagi</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
            margin: 0;
        }
        .container {
            max-width: 900px;
            margin: 40px auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.12);
            padding: 36px 32px 32px 32px;
        }
        h1 {
            text-align: center;
            color: #667eea;
            margin-bottom: 32px;
        }
        .problem-list {
            list-style: none;
            padding: 0;
            margin: 0 0 32px 0;
        }
        .problem-item {
            background: #f8f9fa;
            border-left: 5px solid #dc3545;
            border-radius: 8px;
            margin-bottom: 18px;
            padding: 18px 22px;
            box-shadow: 0 2px 8px rgba(102,126,234,0.04);
            display: flex;
            flex-direction: column;
            gap: 6px;
        }
        .problem-title {
            font-size: 1.18em;
            font-weight: bold;
            color: #222;
        }
        .problem-meta {
            font-size: 0.98em;
            color: #555;
        }
        .back-link {
            display: inline-block;
            margin-top: 18px;
            background: #667eea;
            color: white;
            padding: 10px 22px;
            border-radius: 6px;
            text-decoration: none;
            font-weight: 500;
            transition: background 0.2s;
        }
        .back-link:hover {
            background: #495057;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Parametry wymagające uwagi</h1>
        <ul class="problem-list">
'''
        for p in problematyczne_json:
            html += f'''<li class="problem-item">
                <span class="problem-title">{p['parametr']}</span>
                <span class="problem-meta">Problemy: {', '.join(p['problemy'])}</span>
                <span class="problem-meta">Ostatni status: <b>{p['analiza']['ostatni_status']}</b></span>
                <span class="problem-meta">Liczba pomiarów: {p['analiza']['liczba_punktow']}, Okres: {p['analiza']['okres_dni']} dni</span>
            </li>'''
        html += '''</ul>
        <a href="/" class="back-link">← Powrót do kokpitu</a>
    </div>
</body>
</html>'''
        return html
    except Exception as e:
        return f'<p>Błąd: {str(e)}</p>'

if __name__ == '__main__':
    app.run(debug=False, port=5001, host='0.0.0.0')