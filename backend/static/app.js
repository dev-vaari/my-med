document.getElementById('upload-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch('/analyze', {
        method: 'POST',
        body: formData
    });
    const resultDiv = document.getElementById('result');
    if (response.ok) {
        const data = await response.json();
        if (data.status === 'ok') {
            // Wyczyść poprzednie wyniki
            resultDiv.innerHTML = '';
            
            // === SEKCJA: STATYSTYKI NORM MEDYCZNYCH ===
            if (data.statystyki_norm) {
                const stats = data.statystyki_norm;
                const statsDiv = document.createElement('div');
                statsDiv.className = 'stats-section';
                statsDiv.innerHTML = `
                    <h3 style="margin-top: 0;">📈 Statystyki norm medycznych</h3>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <span class="stat-number">${stats.total}</span>
                            <span class="stat-label">Parametrów</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${stats.norma}</span>
                            <span class="stat-label">W normie</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${stats.za_niskie}</span>
                            <span class="stat-label">Za niskie</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${stats.za_wysokie}</span>
                            <span class="stat-label">Za wysokie</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${stats.nie_określono}</span>
                            <span class="stat-label">Nie określono</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${stats.procent_nieprawidlowe}%</span>
                            <span class="stat-label">Nieprawidłowych</span>
                        </div>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${stats.procent_nieprawidlowe}%"></div>
                    </div>
                `;
                resultDiv.appendChild(statsDiv);
            }
            
            // Sekcja: Parametry do analizy z oceną norm
            if (data.parametry && data.parametry.length > 0) {
                const parametryDiv = document.createElement('div');
                parametryDiv.innerHTML = `
                    <h3>📊 Parametry laboratoryjne z oceną norm (${data.parametry.length})</h3>
                    <table class="params-table">
                        <thead>
                            <tr>
                                <th>Status</th>
                                <th>Parametr</th>
                                <th>Wynik</th>
                                <th>Norma referencyjna</th>
                                <th>Ocena</th>
                                <th>Data</th>
                                <th>Badanie</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${(() => {
                                // Grupuj parametry według badania
                                const grupyBadan = {};
                                data.parametry.forEach(p => {
                                    const badanie = p.badanie || 'Nieokreślone badanie';
                                    if (!grupyBadan[badanie]) {
                                        grupyBadan[badanie] = [];
                                    }
                                    grupyBadan[badanie].push(p);
                                });
                                
                                let html = '';
                                for (const badanie in grupyBadan) {
                                    // Dodaj nagłówek badania
                                    html += '<tr class="test-header"><td colspan="7"><strong>🔬 ' + badanie + '</strong></td></tr>';
                                    
                                    // Dodaj parametry dla tego badania
                                    grupyBadan[badanie].forEach(p => {
                                        // Obsługa norm opisowych i numerycznych
                                        let normRange;
                                        if (p.norma) {
                                            if (p.norma.typ === 'opisowy') {
                                                // Norma opisowa
                                                normRange = p.norma.norma;
                                                if (p.norma.toleruje && p.norma.toleruje.length > 0) {
                                                    normRange += ' (toleruje: ' + p.norma.toleruje.join(', ') + ')';
                                                }
                                            } else {
                                                // Norma numeryczna
                                                normRange = p.norma.min + '-' + p.norma.max + ' ' + (p.norma.jednostka || '');
                                            }
                                        } else {
                                            normRange = 'nie określono norm';
                                        }
                                        
                                        const ocenaText = {
                                            'za_niskie': '⬇️ Za niskie',
                                            'norma': '✅ W normie', 
                                            'za_wysokie': '⬆️ Za wysokie',
                                            'nieprawidłowe': '⚠️ Nieprawidłowe',
                                            'nie_określono': '❓ Nie określono',
                                            'brak_wartosci': '❌ Brak wartości'
                                        };
                                        html += '<tr class="param-row ' + (p.status_class || 'no-norm') + '">' +
                                            '<td><span class="param-status ' + (p.status_class || 'no-norm') + '"></span></td>' +
                                            '<td><strong>' + (p.parametr || '') + '</strong><br><small class="norm-range">' + (p.opis || '') + '</small></td>' +
                                            '<td><strong>' + (p.wynik || '') + '</strong></td>' +
                                            '<td class="norm-range">' + normRange + '</td>' +
                                            '<td>' + (ocenaText[p.ocena] || p.ocena) + '</td>' +
                                            '<td>' + (p.data || '') + '</td>' +
                                            '<td>' + (p.badanie || '') + '</td>' +
                                            '</tr>';
                                    });
                                }
                                return html;
                            })()}
                        </tbody>
                    </table>
                `;
                resultDiv.appendChild(parametryDiv);
                
                // Alerty dla nieprawidłowych wartości
                const nieprawidlowe = data.parametry.filter(p => 
                    p.ocena === 'za_niskie' || p.ocena === 'za_wysokie' || p.ocena === 'nieprawidłowe'
                );
                
                if (nieprawidlowe.length > 0) {
                    // Pogrupuj parametry według typu odchylenia
                    const zaNiskie = nieprawidlowe.filter(p => p.ocena === 'za_niskie');
                    const zaWysokie = nieprawidlowe.filter(p => p.ocena === 'za_wysokie');
                    const nieprawidloweOpisowe = nieprawidlowe.filter(p => p.ocena === 'nieprawidłowe');
                    
                    const alertDiv = document.createElement('div');
                    let alertHTML = '<h4 style="color: #d32f2f;">⚠️ Parametry wymagające uwagi (' + nieprawidlowe.length + ')</h4>';
                    
                    // Sekcja: Wartości poniżej normy
                    if (zaNiskie.length > 0) {
                        alertHTML += '<h5 style="color: #1976d2; margin-top: 20px; margin-bottom: 10px;">⬇️ Wartości poniżej normy (' + zaNiskie.length + ')</h5>';
                        alertHTML += zaNiskie.map(p => {
                            const normaText = p.norma ? '(norma: ' + p.norma.min + '-' + p.norma.max + ' ' + (p.norma.jednostka || '') + ')' : '';
                            return '<div class="alert-low">' +
                                '<strong>' + p.parametr + '</strong>: ' + p.wynik + ' ' + normaText +
                                ' - <em>Wartość poniżej normy</em>' +
                                (p.badanie ? ' <small style="color: #666;">(' + p.badanie + ')</small>' : '') +
                                '</div>';
                        }).join('');
                    }
                    
                    // Sekcja: Wartości powyżej normy  
                    if (zaWysokie.length > 0) {
                        alertHTML += '<h5 style="color: #d32f2f; margin-top: 20px; margin-bottom: 10px;">⬆️ Wartości powyżej normy (' + zaWysokie.length + ')</h5>';
                        alertHTML += zaWysokie.map(p => {
                            const normaText = p.norma ? '(norma: ' + p.norma.min + '-' + p.norma.max + ' ' + (p.norma.jednostka || '') + ')' : '';
                            return '<div class="alert-high">' +
                                '<strong>' + p.parametr + '</strong>: ' + p.wynik + ' ' + normaText +
                                ' - <em>Wartość powyżej normy</em>' +
                                (p.badanie ? ' <small style="color: #666;">(' + p.badanie + ')</small>' : '') +
                                '</div>';
                        }).join('');
                    }
                    
                    // Sekcja: Wartości nieprawidłowe (normy opisowe)
                    if (nieprawidloweOpisowe.length > 0) {
                        alertHTML += '<h5 style="color: #ff9800; margin-top: 20px; margin-bottom: 10px;">⚠️ Wartości nieprawidłowe (' + nieprawidloweOpisowe.length + ')</h5>';
                        alertHTML += nieprawidloweOpisowe.map(p => {
                            const normaText = p.norma && p.norma.norma ? '(norma: ' + p.norma.norma + ')' : '';
                            return '<div class="alert-incorrect">' +
                                '<strong>' + p.parametr + '</strong>: ' + p.wynik + ' ' + normaText +
                                ' - <em>Wartość nieprawidłowa</em>' +
                                (p.badanie ? ' <small style="color: #666;">(' + p.badanie + ')</small>' : '') +
                                '</div>';
                        }).join('');
                    }
                    
                    alertDiv.innerHTML = alertHTML;
                    resultDiv.appendChild(alertDiv);
                }
            }
            
            // Sekcja: Opisy procedur diagnostycznych
            if (data.opisy_procedur && Object.keys(data.opisy_procedur).length > 0) {
                // Filtruj procedury - usuń puste opisy
                const niepusteProcedury = {};
                for (const nazwa in data.opisy_procedur) {
                    const tekst = data.opisy_procedur[nazwa];
                    if (tekst && tekst.trim().length > 0) {
                        niepusteProcedury[nazwa] = tekst;
                    }
                }
                
                if (Object.keys(niepusteProcedury).length > 0) {
                    const proceduryDiv = document.createElement('div');
                    proceduryDiv.innerHTML = '<h3>🩺 Procedury diagnostyczne (' + Object.keys(niepusteProcedury).length + ')</h3>';
                    
                    for (const nazwa in niepusteProcedury) {
                        const tekst = niepusteProcedury[nazwa];
                        const proceduraDiv = document.createElement('div');
                        proceduraDiv.style.marginBottom = '15px';
                        proceduraDiv.style.border = '1px solid #007cba';
                        proceduraDiv.style.padding = '10px';
                        proceduraDiv.style.borderRadius = '5px';
                        proceduraDiv.style.background = '#f0f8ff';
                        proceduraDiv.innerHTML = '<h4 style="margin-top: 0; color: #007cba;">' + nazwa + '</h4>' +
                            '<pre style="white-space: pre-wrap; font-size: 0.9em; background: #fff; padding: 10px; border-radius: 3px; border: 1px solid #ddd;">' + tekst + '</pre>';
                        proceduryDiv.appendChild(proceduraDiv);
                    }
                    resultDiv.appendChild(proceduryDiv);
                }
            }
            
            // Sekcja: Sekcje tekstowe dokumentu
            if (data.sekcje_tekstowe && Object.keys(data.sekcje_tekstowe).length > 0) {
                const sekcjeDiv = document.createElement('div');
                sekcjeDiv.innerHTML = '<h3>📄 Sekcje dokumentu (' + Object.keys(data.sekcje_tekstowe).length + ')</h3>';
                
                for (const nazwa in data.sekcje_tekstowe) {
                    const tekst = data.sekcje_tekstowe[nazwa];
                    const sekcjaDiv = document.createElement('div');
                    sekcjaDiv.style.marginBottom = '15px';
                    sekcjaDiv.style.border = '1px solid #ddd';
                    sekcjaDiv.style.padding = '10px';
                    sekcjaDiv.style.borderRadius = '5px';
                    sekcjaDiv.innerHTML = '<h4 style="margin-top: 0; color: #333;">' + nazwa + '</h4>' +
                        '<pre style="white-space: pre-wrap; font-size: 0.9em; background: #f9f9f9; padding: 10px; border-radius: 3px;">' + tekst + '</pre>';
                    sekcjeDiv.appendChild(sekcjaDiv);
                }
                resultDiv.appendChild(sekcjeDiv);
            }
            
            // Komunikat o statusie
            const statusDiv = document.createElement('div');
            statusDiv.style.background = '#e8f5e8';
            statusDiv.style.padding = '10px';
            statusDiv.style.borderRadius = '5px';
            statusDiv.style.marginBottom = '20px';
            statusDiv.innerHTML = '<strong>✅ ' + data.message + '</strong>';
            resultDiv.insertBefore(statusDiv, resultDiv.firstChild);
            
            // Przycisk do przejścia do pełnej analizy
            const analysisButton = document.createElement('button');
            analysisButton.textContent = '📊 Zobacz pełną analizę';
            analysisButton.style.background = '#007cba';
            analysisButton.style.color = 'white';
            analysisButton.style.border = 'none';
            analysisButton.style.padding = '10px 20px';
            analysisButton.style.borderRadius = '5px';
            analysisButton.style.cursor = 'pointer';
            analysisButton.style.marginBottom = '20px';
            analysisButton.onclick = function() {
                // Zapisz dane w sessionStorage
                sessionStorage.setItem('analysisData_v2', JSON.stringify(data));
                // Przekieruj do strony analizy
                window.location.href = '/analysis';
            };
            resultDiv.insertBefore(analysisButton, resultDiv.firstChild);
        } else {
            resultDiv.innerHTML = '<div style="background: #ffe8e8; padding: 10px; border-radius: 5px;">❌ ' + (data.message || 'Błąd analizy') + '</div>';
        }
    } else {
        resultDiv.innerHTML = '<div style="background: #ffe8e8; padding: 10px; border-radius: 5px;">❌ Błąd analizy pliku.</div>';
    }
});