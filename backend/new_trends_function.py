@app.route('/trends')
def trends():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>WebMed - Analiza Trendów</title>
        <meta charset="UTF-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .button { background: #dc3545; color: white; padding: 12px 25px; border: none; border-radius: 4px; cursor: pointer; margin: 5px; font-size: 16px; }
            .button:hover { background: #c82333; }
            .button:disabled { background: #6c757d; cursor: not-allowed; }
            .back-link a { color: #007bff; text-decoration: none; }
            .control-group { margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background: #f8f9fa; }
            select { padding: 8px; margin: 10px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; min-width: 300px; }
            .result { background: white; padding: 20px; border-radius: 4px; margin: 20px 0; border: 1px solid #ddd; max-height: 500px; overflow-y: auto; }
            .loading { color: #666; text-align: center; }
            .param-info { font-size: 14px; color: #666; margin-left: 10px; }
            .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }
            .stat-card { background: #e9ecef; padding: 15px; border-radius: 8px; text-align: center; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="back-link"><a href="/">← Powrót do kokpitu</a></div>
            <h1>📈 Analiza Trendów Medycznych</h1>
            <p>Wybierz parametr do szczegółowej analizy trendu</p>
            
            <div class="control-group">
                <h3>Wybór parametru do analizy</h3>
                <select id="parameterSelect">
                    <option value="">Ładowanie parametrów...</option>
                </select>
                <span class="param-info" id="paramInfo"></span>
                <br><br>
                <button class="button" onclick="analyzeTrend()" id="analyzeBtn" disabled>Analizuj Trend</button>
            </div>
            
            <div class="stats" id="statsContainer" style="display: none;">
                <div class="stat-card">
                    <strong>Dostępne parametry</strong>
                    <div id="totalParams">-</div>
                </div>
                <div class="stat-card">
                    <strong>Z historią (≥2 pomiary)</strong>
                    <div id="historyParams">-</div>
                </div>
                <div class="stat-card">
                    <strong>Nadaje się do wykresów (≥3 pomiary)</strong>
                    <div id="chartParams">-</div>
                </div>
            </div>
            
            <div id="result"></div>
        </div>
        
        <script>
            let allParameters = [];
            
            // Załaduj parametry przy starcie
            loadParameters();
            
            function loadParameters() {
                fetch('/api/parameters')
                    .then(response => response.json())
                    .then(data => {
                        allParameters = data.all_parameters;
                        const select = document.getElementById('parameterSelect');
                        select.innerHTML = '<option value="">-- Wybierz parametr --</option>';
                        
                        data.all_parameters.forEach(([param, count]) => {
                            const option = document.createElement('option');
                            option.value = param;
                            option.textContent = param + ' (' + count + ' pomiarów)';
                            if (count < 2) {
                                option.style.color = '#999';
                                option.textContent += ' - za mało danych';
                            }
                            select.appendChild(option);
                        });
                        
                        // Pokaż statystyki
                        document.getElementById('totalParams').textContent = data.total_unique;
                        document.getElementById('historyParams').textContent = data.all_parameters.filter(([,count]) => count >= 2).length;
                        document.getElementById('chartParams').textContent = data.chart_parameters.length;
                        document.getElementById('statsContainer').style.display = 'grid';
                    })
                    .catch(error => {
                        document.getElementById('parameterSelect').innerHTML = '<option value="">Błąd ładowania parametrów</option>';
                        console.error('Błąd:', error);
                    });
            }
            
            function onParameterChange() {
                const select = document.getElementById('parameterSelect');
                const selectedParam = select.value;
                const analyzeBtn = document.getElementById('analyzeBtn');
                const paramInfo = document.getElementById('paramInfo');
                
                if (selectedParam) {
                    const paramData = allParameters.find(([name, count]) => name === selectedParam);
                    if (paramData) {
                        const [name, count] = paramData;
                        paramInfo.textContent = count + ' pomiarów';
                        analyzeBtn.disabled = count < 2;
                        if (count < 2) {
                            paramInfo.textContent += ' (za mało danych do analizy)';
                            paramInfo.style.color = '#dc3545';
                        } else {
                            paramInfo.style.color = '#28a745';
                        }
                    }
                } else {
                    paramInfo.textContent = '';
                    analyzeBtn.disabled = true;
                }
            }
            
            // Dodaj event listener
            document.getElementById('parameterSelect').addEventListener('change', onParameterChange);
            
            function analyzeTrend() {
                const selectedParam = document.getElementById('parameterSelect').value;
                if (!selectedParam) {
                    alert('Wybierz parametr do analizy');
                    return;
                }
                
                document.getElementById('result').innerHTML = '<div class="loading">Analizowanie trendu dla parametru: ' + selectedParam + '...</div>';
                
                fetch('/api/trends/' + encodeURIComponent(selectedParam))
                    .then(response => response.json())
                    .then(data => {
                        if (data.status === 'ok') {
                            displayTrendAnalysis(data);
                        } else {
                            document.getElementById('result').innerHTML = '<div style="color: red;">Błąd: ' + data.message + '</div>';
                        }
                    })
                    .catch(error => {
                        document.getElementById('result').innerHTML = '<div style="color: red;">Błąd analizy: ' + error + '</div>';
                    });
            }
            
            function displayTrendAnalysis(data) {
                const analiza = data.analiza;
                const pomiary = data.wszystkie_pomiary;
                
                let html = '<h3>📊 Analiza trendu: ' + analiza.parametr + '</h3>';
                
                // Podsumowanie
                html += '<div style="background: #e8f4f8; padding: 15px; border-radius: 8px; margin: 15px 0;">';
                html += '<h4>📈 Podsumowanie trendu</h4>';
                html += '<p><strong>Trend:</strong> ' + analiza.trend + '</p>';
                html += '<p><strong>Liczba pomiarów:</strong> ' + analiza.liczba_pomiarow + '</p>';
                html += '<p><strong>Zakres czasowy:</strong> ' + analiza.pierwszy_pomiar.data.substring(0,10) + ' - ' + analiza.ostatni_pomiar.data.substring(0,10) + '</p>';
                html += '<p><strong>Zmiana całkowita:</strong> ' + analiza.zmiana_calkowita.toFixed(2) + ' (' + analiza.zmiana_procent.toFixed(1) + '%)</p>';
                html += '<p><strong>Procent w normie:</strong> ' + analiza.procent_w_normie + '%</p>';
                html += '</div>';
                
                // Ostatni pomiar
                html += '<div style="background: #fff3cd; padding: 15px; border-radius: 8px; margin: 15px 0;">';
                html += '<h4>🔍 Ostatni pomiar</h4>';
                html += '<p><strong>Data:</strong> ' + analiza.ostatni_pomiar.data + '</p>';
                html += '<p><strong>Wartość:</strong> ' + analiza.ostatni_pomiar.wartosc + '</p>';
                html += '<p><strong>Ocena:</strong> ' + analiza.ostatni_pomiar.ocena + '</p>';
                html += '</div>';
                
                // Historia pomiarów
                html += '<h4>📋 Historia pomiarów</h4>';
                html += '<div style="max-height: 300px; overflow-y: auto; border: 1px solid #ddd; border-radius: 4px;">';
                html += '<table style="width: 100%; border-collapse: collapse;">';
                html += '<tr style="background: #f8f9fa;"><th style="padding: 8px; border: 1px solid #ddd;">Data</th><th style="padding: 8px; border: 1px solid #ddd;">Wartość</th><th style="padding: 8px; border: 1px solid #ddd;">Ocena</th><th style="padding: 8px; border: 1px solid #ddd;">Plik</th></tr>';
                
                pomiary.forEach(pomiar => {
                    let bgColor = '#fff';
                    if (pomiar.ocena === 'norma') bgColor = '#d4edda';
                    else if (pomiar.ocena === 'za_niskie') bgColor = '#cce7ff';
                    else if (pomiar.ocena === 'za_wysokie') bgColor = '#f8d7da';
                    
                    html += '<tr style="background: ' + bgColor + ';">';
                    html += '<td style="padding: 8px; border: 1px solid #ddd;">' + pomiar.data.substring(0,16) + '</td>';
                    html += '<td style="padding: 8px; border: 1px solid #ddd;">' + pomiar.wartosc + '</td>';
                    html += '<td style="padding: 8px; border: 1px solid #ddd;">' + pomiar.ocena + '</td>';
                    html += '<td style="padding: 8px; border: 1px solid #ddd;">' + pomiar.plik + '</td>';
                    html += '</tr>';
                });
                
                html += '</table></div>';
                
                document.getElementById('result').innerHTML = html;
            }
        </script>
    </body>
    </html>
    """)