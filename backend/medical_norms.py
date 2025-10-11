#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
System norm medycznych dla parametrów laboratoryjnych
Umożliwia ocenę czy wyniki są za niskie, w normie, czy za wysokie
"""

import re
from typing import Dict, Tuple, Optional, List

# Normy referencyjne dla parametrów laboratoryjnych
# Format: 'parametr': {'min': wartość_min, 'max': wartość_max, 'jednostka': 'jednostka', 'opis': 'opis'}

NORMY_REFERENCYJNE = {
    # === GAZOMETRIA - ROZSZERZONA ===
    'pH': {'min': 7.35, 'max': 7.45, 'jednostka': '', 'opis': 'Odczyn krwi'},
    'pCO2': {'min': 35, 'max': 45, 'jednostka': 'mmHg', 'opis': 'Ciśnienie parcjalne CO2'},
    'pO2': {'min': 80, 'max': 100, 'jednostka': 'mmHg', 'opis': 'Ciśnienie parcjalne O2'},
    'BE': {'min': -2, 'max': 2, 'jednostka': 'mmol/L', 'opis': 'Nadmiar zasad'},
    'SBE': {'min': -2, 'max': 2, 'jednostka': 'mmol/L', 'opis': 'Nadmiar zasad standardowy'},
    'cBase(B),c': {'min': -2, 'max': 2, 'jednostka': 'mmol/L', 'opis': 'Nadmiar zasad we krwi całkowitej'},
    'HCO3': {'min': 22, 'max': 26, 'jednostka': 'mmol/L', 'opis': 'Wodorowęglany'},
    'cHCO3-(P),c': {'min': 22, 'max': 26, 'jednostka': 'mmol/L', 'opis': 'Wodorowęglany plazmy'},
    'cHCO3-(P,st),c': {'min': 22, 'max': 26, 'jednostka': 'mmol/L', 'opis': 'Wodorowęglany plazmy standardowe'},
    'SaO2': {'min': 95, 'max': 100, 'jednostka': '%', 'opis': 'Nasycenie tlenowe krwi'},
    'sO2': {'min': 95, 'max': 100, 'jednostka': '%', 'opis': 'Nasycenie tlenowe'},
    'a/ApO2,T': {'min': 95, 'max': 100, 'jednostka': '%', 'opis': 'Stosunek ciśnień parcjalnych tlenu'},
    'BO2,c': {'min': 18, 'max': 22, 'jednostka': 'vol%', 'opis': 'Zawartość tlenu w krwi'},
    'ctO2,c': {'min': 18, 'max': 22, 'jednostka': 'Vol%', 'opis': 'Całkowita zawartość tlenu'},
    'ctCO2(B),c': {'min': 48, 'max': 55, 'jednostka': 'vol%', 'opis': 'Całkowita zawartość CO2 w krwi'},
    'FO2Hb': {'min': 95, 'max': 98, 'jednostka': '%', 'opis': 'Frakcja oksyhemoglobiny'},
    'FHHb': {'min': 2, 'max': 5, 'jednostka': '%', 'opis': 'Frakcja deoksyhemoglobiny'}, 
    'FCOHb': {'min': 0, 'max': 3, 'jednostka': '%', 'opis': 'Frakcja karboksyhemoglobiny'},
    'FMetHb': {'min': 0, 'max': 2, 'jednostka': '%', 'opis': 'Frakcja methemoglobiny'},
    'FO2(I)': {'min': 21, 'max': 21, 'jednostka': '%', 'opis': 'Frakcja tlenu w powietrzu'},
    'pO2(A-a,T ),e': {'min': 5, 'max': 15, 'jednostka': 'mmHg', 'opis': 'Gradient pęcherzykowo-tętniczy tlenu'},
    'pO2(a)/FO2(I),c': {'min': 400, 'max': 500, 'jednostka': 'mmHg', 'opis': 'Stosunek PaO2/FiO2'},
    'RI': {'min': 0, 'max': 50, 'jednostka': '%', 'opis': 'Indeks oddechowy'},
    'cLac': {'min': 0.5, 'max': 2.2, 'jednostka': 'mmol/L', 'opis': 'Mleczan'}, 
    'mOsm': {'min': 275, 'max': 295, 'jednostka': 'mmol/kg', 'opis': 'Osmolalność'},
    'Anion gap': {'min': 8, 'max': 16, 'jednostka': 'mmol/L', 'opis': 'Luka anionowa'},
    
    # === ELEKTROLITY - ROZSZERZONE ===
    'Na': {'min': 136, 'max': 145, 'jednostka': 'mmol/L', 'opis': 'Sód'},
    'cNa+': {'min': 136, 'max': 145, 'jednostka': 'mmol/L', 'opis': 'Sód zjonizowany'},
    'K': {'min': 3.5, 'max': 5.1, 'jednostka': 'mmol/L', 'opis': 'Potas'},
    'cK+': {'min': 3.5, 'max': 5.1, 'jednostka': 'mmol/L', 'opis': 'Potas zjonizowany'},
    'Cl': {'min': 98, 'max': 107, 'jednostka': 'mmol/L', 'opis': 'Chlorki'},
    'cCl-': {'min': 98, 'max': 107, 'jednostka': 'mmol/L', 'opis': 'Chlorki zjonizowane'},
    'Ca': {'min': 2.2, 'max': 2.65, 'jednostka': 'mmol/L', 'opis': 'Wapń całkowity'},
    'cCa2+': {'min': 1.15, 'max': 1.35, 'jednostka': 'mmol/L', 'opis': 'Wapń zjonizowany'},
    'cCa(7.4)': {'min': 1.15, 'max': 1.35, 'jednostka': 'mmol/L', 'opis': 'Wapń zjonizowany skorygowany do pH 7.4'},
    'Mg': {'min': 0.75, 'max': 1.25, 'jednostka': 'mmol/L', 'opis': 'Magnez'},
    'P': {'min': 0.8, 'max': 1.5, 'jednostka': 'mmol/L', 'opis': 'Fosfor'},
    
    # === GLUKOZA ===
    'Glu': {'min': 70, 'max': 99, 'jednostka': 'mg/dl', 'opis': 'Glukoza na czczo'},
    'cGlu': {'min': 70, 'max': 99, 'jednostka': 'mg/dl', 'opis': 'Glukoza'},
    
    # === MORFOLOGIA - ROZSZERZONA ===
    'WBC': {'min': 4.0, 'max': 10.0, 'jednostka': '10³/μL', 'opis': 'Leukocyty'},
    'LEUKOCYTY': {'min': 4.0, 'max': 10.0, 'jednostka': '10³/μL', 'opis': 'Leukocyty'},
    'RBC': {'min': 4.5, 'max': 5.5, 'jednostka': '10⁶/μL', 'opis': 'Erytrocyty'},
    'ERYTROCYTY': {'min': 4.5, 'max': 5.5, 'jednostka': '10⁶/μL', 'opis': 'Erytrocyty'},
    'Hb': {'min': 12.0, 'max': 16.0, 'jednostka': 'g/dL', 'opis': 'Hemoglobina'},
    'HEMOGLOBINA': {'min': 12.0, 'max': 16.0, 'jednostka': 'g/dl', 'opis': 'Hemoglobina'},
    'ctHb': {'min': 12.0, 'max': 16.0, 'jednostka': 'g/dL', 'opis': 'Hemoglobina całkowita'},
    'Ht': {'min': 36.0, 'max': 48.0, 'jednostka': '%', 'opis': 'Hematokryt'},
    'HEMATOKRYT': {'min': 36.0, 'max': 48.0, 'jednostka': '%', 'opis': 'Hematokryt'},
    'Hct,c': {'min': 36.0, 'max': 48.0, 'jednostka': '%', 'opis': 'Hematokryt'},
    'PLT': {'min': 150, 'max': 450, 'jednostka': '10³/μL', 'opis': 'Płytki krwi'},
    'PŁYTKI KRWI': {'min': 150, 'max': 450, 'jednostka': '10³/μL', 'opis': 'Płytki krwi'},
    'MPV': {'min': 7, 'max': 12, 'jednostka': 'fL', 'opis': 'Średnia objętość płytek'},
    'PDW': {'min': 9, 'max': 16, 'jednostka': 'fL', 'opis': 'Szerokość rozkładu objętości płytek'},
    'P-LCR': {'min': 19, 'max': 47, 'jednostka': '%', 'opis': 'Stosunek dużych płytek krwi'},
    'MCV': {'min': 80, 'max': 100, 'jednostka': 'fL', 'opis': 'Średnia objętość krwinki'},
    'MCH': {'min': 27, 'max': 32, 'jednostka': 'pg', 'opis': 'Średnia masa hemoglobiny w krwince'},
    'MCHC': {'min': 32, 'max': 36, 'jednostka': 'g/dL', 'opis': 'Średnie stężenie hemoglobiny w krwince'},
    'RDW-CV': {'min': 11.5, 'max': 14.5, 'jednostka': '%', 'opis': 'Szerokość rozkładu objętości erytrocytów (CV)'},
    'RDW-SD': {'min': 39, 'max': 52, 'jednostka': 'fL', 'opis': 'Szerokość rozkładu objętości erytrocytów (SD)'},
    
    # === ROZMAZ KRWI ===
    'NEUTROFILE': {'min': 50, 'max': 70, 'jednostka': '%', 'opis': 'Neutrofile'},
    'NEUTROFILE#': {'min': 2.5, 'max': 6, 'jednostka': '10³/uL', 'opis': 'Liczba bezwzględna neutrofilów'},
    'IMMATURE_GRANULOCYTES': {'min': 0, 'max': 0.5, 'jednostka': '%', 'opis': 'Niedojrzałe granulocyty (procent)'},
    'IMMATURE_GRANULOCYTES_ABS': {'min': 0, 'max': 0.05, 'jednostka': '10³/μL', 'opis': 'Niedojrzałe granulocyty (liczba bezwzględna)'},
    'LIMFOCYTY': {'min': 20, 'max': 40, 'jednostka': '%', 'opis': 'Limfocyty'},
    'MONOCYTY': {'min': 2, 'max': 8, 'jednostka': '%', 'opis': 'Monocyty'},
    'EOZYNOFILIE': {'min': 1, 'max': 4, 'jednostka': '%', 'opis': 'Eozynofile'},
    'BAZOFILE': {'min': 0, 'max': 1, 'jednostka': '%', 'opis': 'Bazofile'},
    
    # === RETIKULOCYTY ===
    'RETIKULOCYTY': {'min': 0.5, 'max': 2.5, 'jednostka': '%', 'opis': 'Retikulocyty'},
    'RETIKULOCYTY#': {'min': 22, 'max': 94, 'jednostka': '10³/uL', 'opis': 'Liczba bezwzględna retikulocytów'},
    'IRF': {'min': 2, 'max': 15, 'jednostka': '%', 'opis': 'Fraction of immature reticulocytes'},
    'LFR': {'min': 85, 'max': 98, 'jednostka': '%', 'opis': 'Low fluorescence ratio'},
    'HFR': {'min': 0, 'max': 5, 'jednostka': '%', 'opis': 'High fluorescence ratio'},
    'MFR': {'min': 2, 'max': 14, 'jednostka': '%', 'opis': 'Medium fluorescence ratio'},
    'RET-HE': {'min': 28, 'max': 35, 'jednostka': 'pg', 'opis': 'Zawartość hemoglobiny w retikulocytach'},
    
    # === PARAMETRY ERYTROCYTÓW ===
    'HYPER-RBC ( erytrocyty hyperchromiczne)': {'min': 0.7, 'max': 1.3, 'jednostka': '%', 'opis': 'Erytrocyty hyperchromiczne'},
    'HYPO-RBC ( erytrocyty hypochromiczne)': {'min': 0, 'max': 0.6, 'jednostka': '%', 'opis': 'Erytrocyty hypochromiczne'},
    
    # === BIOCHEMIA ===
    'ALT': {'min': 0, 'max': 40, 'jednostka': 'U/L', 'opis': 'Aminotransferaza alaninowa'},
    'AST': {'min': 0, 'max': 35, 'jednostka': 'U/L', 'opis': 'Aminotransferaza asparaginianowa'},
    'CK': {'min': 30, 'max': 200, 'jednostka': 'U/L', 'opis': 'Kinaza kreatynowa'},
    'CK-MB': {'min': 0, 'max': 25, 'jednostka': 'U/L', 'opis': 'Kinaza kreatynowa MB'},
    'LDH': {'min': 120, 'max': 246, 'jednostka': 'U/L', 'opis': 'Dehydrogenaza mleczanowa'},
    'Creatinine': {'min': 0.6, 'max': 1.2, 'jednostka': 'mg/dL', 'opis': 'Kreatynina'},
    'Urea': {'min': 15, 'max': 45, 'jednostka': 'mg/dL', 'opis': 'Mocznik'},
    'BUN': {'min': 7, 'max': 21, 'jednostka': 'mg/dL', 'opis': 'Azot mocznikowy'},
    'TotalBilirubin': {'min': 0.3, 'max': 1.2, 'jednostka': 'mg/dL', 'opis': 'Bilirubina całkowita'},
    'ctBil': {'min': 0.3, 'max': 1.2, 'jednostka': 'mg/dl', 'opis': 'Bilirubina całkowita'},
    'DirectBilirubin': {'min': 0.0, 'max': 0.3, 'jednostka': 'mg/dL', 'opis': 'Bilirubina bezpośrednia'},
    'Albumin': {'min': 3.5, 'max': 5.2, 'jednostka': 'g/dL', 'opis': 'Albumina'},
    'TotalProtein': {'min': 6.0, 'max': 8.3, 'jednostka': 'g/dL', 'opis': 'Białko całkowite'},
    'GLUKOZA': {'min': 70, 'max': 99, 'jednostka': 'mg/dL', 'opis': 'Glukoza na czczo'},
    'Glucose': {'min': 70, 'max': 99, 'jednostka': 'mg/dL', 'opis': 'Glukoza na czczo'},
    'URIC_ACID': {'min': 3.5, 'max': 7.2, 'jednostka': 'mg/dL', 'opis': 'Kwas moczowy'},
    
    # === ELEKTROLITY ===
    'SÓD': {'min': 136, 'max': 146, 'jednostka': 'mmol/L', 'opis': 'Sód'},
    'Potas': {'min': 3.5, 'max': 5.1, 'jednostka': 'mmol/L', 'opis': 'Potas'},
    'CHLORKI': {'min': 96, 'max': 106, 'jednostka': 'mmol/L', 'opis': 'Chlorki'},
    
    # === MARKERY SERCOWE ===
    'TROPONINA': {'min': 0, 'max': 34.2, 'jednostka': 'pg/mL', 'opis': 'Troponina I'},
    'TROPONINA I': {'min': 0, 'max': 34.2, 'jednostka': 'pg/mL', 'opis': 'Troponina I'},
    'NTPROBNP': {'min': 0, 'max': 125, 'jednostka': 'pg/mL', 'opis': 'NT-proBNP'},
    
    # === ENZYMY ===
    'AMYLAZA': {'min': 30, 'max': 110, 'jednostka': 'U/L', 'opis': 'Amylaza'},
    'LIPAZA': {'min': 10, 'max': 60, 'jednostka': 'U/L', 'opis': 'Lipaza'},
    'GGT': {'min': 0, 'max': 55, 'jednostka': 'U/L', 'opis': 'Gamma-glutamylotransferaza'},
    'FOSFATAZA_ALKALICZNA': {'min': 44, 'max': 147, 'jednostka': 'U/L', 'opis': 'Fosfataza alkaliczna'},
    
    # === MINERAŁY I ELEKTROLITY ===
    'WAPN': {'min': 8.5, 'max': 10.5, 'jednostka': 'mg/dL', 'opis': 'Wapń całkowity'},
    'MAGNESIUM': {'min': 1.7, 'max': 2.2, 'jednostka': 'mg/dL', 'opis': 'Magnez'},
    
    # === ŻELAZO I METABOLIZM ===
    'IRON': {'min': 60, 'max': 170, 'jednostka': 'μg/dL', 'opis': 'Żelazo'},
    'FERRITIN': {'min': 12, 'max': 300, 'jednostka': 'ng/mL', 'opis': 'Ferrytyna'},
    'TIBC': {'min': 250, 'max': 450, 'jednostka': 'μg/dL', 'opis': 'Całkowita zdolność wiązania żelaza'},
    'UIBC': {'min': 150, 'max': 375, 'jednostka': 'μg/dL', 'opis': 'Nienasycona zdolność wiązania żelaza'},
    'TSAT': {'min': 20, 'max': 50, 'jednostka': '%', 'opis': 'Saturacja transferyny'},
    
    # === KOAGULOLOGIA ===
    'PT': {'min': 11, 'max': 13, 'jednostka': 's', 'opis': 'Czas protrombinowy'},
    'PTT': {'min': 25, 'max': 35, 'jednostka': 's', 'opis': 'Czas tromboplastynowy częściowy'},
    'INR': {'min': 0.8, 'max': 1.2, 'jednostka': '', 'opis': 'Międzynarodowy wskaźnik znormalizowany'},
    'DDIMER': {'min': 0, 'max': 0.5, 'jednostka': 'μg/mL', 'opis': 'D-dimery'},
    'FIBRINOGEN': {'min': 200, 'max': 400, 'jednostka': 'mg/dL', 'opis': 'Fibrynogen'},
    'FIBRINOGEN_GL': {'min': 2.0, 'max': 3.93, 'jednostka': 'g/L', 'opis': 'Fibrynogen'},
    'PT_ACT': {'min': 80, 'max': 120, 'jednostka': '%', 'opis': 'PT-Aktywność czasu protrombinowego'},
    'FIBRINOGEN_ACT': {'min': 80, 'max': 120, 'jednostka': '%', 'opis': 'Aktywność fibrynogenu'},
    
    # === LEKI (MONITOROWANIE) ===
    'TACRO': {'min': 5, 'max': 15, 'jednostka': 'ng/mL', 'opis': 'Takrolimus'},
    'MPA': {'min': 1, 'max': 3.5, 'jednostka': 'μg/mL', 'opis': 'Kwas mykofenolowy'},
    
    # === LIPIDOGRAM ===
    'Cholesterol': {'min': 0, 'max': 200, 'jednostka': 'mg/dL', 'opis': 'Cholesterol całkowity'},
    'HDL': {'min': 40, 'max': 999, 'jednostka': 'mg/dL', 'opis': 'Cholesterol HDL (dobry)'},
    'LDL': {'min': 0, 'max': 100, 'jednostka': 'mg/dL', 'opis': 'Cholesterol LDL (zły)'},
    'Triglycerides': {'min': 0, 'max': 150, 'jednostka': 'mg/dL', 'opis': 'Triglicerydy'},
    
    # === PARAMETRY SERCA (ECHO) ===
    'LVEF': {'min': 55, 'max': 70, 'jednostka': '%', 'opis': 'Frakcja wyrzutowa lewej komory'},
    'LVRWT': {'min': 0.32, 'max': 0.42, 'jednostka': '', 'opis': 'Względna grubość ściany lewej komory'},
    'TAPSE': {'min': 1.7, 'max': 2.6, 'jednostka': 'cm', 'opis': 'Amplituda skurczu płaszczyzny pierścienia trójdzielnego'},
    'E/A': {'min': 0.8, 'max': 2.0, 'jednostka': '', 'opis': 'Stosunek fal E/A'},
    'IVS': {'min': 0.6, 'max': 1.1, 'jednostka': 'cm', 'opis': 'Grubość przegrody międzykomorowej'},
    'LVPW': {'min': 0.6, 'max': 1.1, 'jednostka': 'cm', 'opis': 'Grubość tylnej ściany lewej komory'},
    'LVEDD': {'min': 3.9, 'max': 5.3, 'jednostka': 'cm', 'opis': 'Wymiar rozkurczowy lewej komory'},
    'LVESD': {'min': 2.0, 'max': 3.5, 'jednostka': 'cm', 'opis': 'Wymiar skurczowy lewej komory'},
    
    # === PARAMETRY EKG ===
    'HR': {'min': 60, 'max': 100, 'jednostka': '/min', 'opis': 'Częstość rytmu serca'},
    'Częstość': {'min': 60, 'max': 100, 'jednostka': '/min', 'opis': 'Częstość rytmu serca'},
    
    # === PARAMETRY TARCZYCY ===
    'TSH': {'min': 0.4, 'max': 4.0, 'jednostka': 'mIU/L', 'opis': 'Hormon tyreotropowy'},
    'TSH_3GEN': {'min': 0.4, 'max': 4.0, 'jednostka': 'uIU/mL', 'opis': 'TSH 3-cia generacja'},
    'fT3': {'min': 2.3, 'max': 4.2, 'jednostka': 'pg/mL', 'opis': 'Wolna trójjodotyronina'},
    'FT3': {'min': 2.3, 'max': 4.2, 'jednostka': 'pg/mL', 'opis': 'Wolna trójjodotyronina'},
    'fT4': {'min': 0.8, 'max': 1.8, 'jednostka': 'ng/dL', 'opis': 'Wolna tyroksyna'},
    'FT4': {'min': 0.8, 'max': 1.8, 'jednostka': 'ng/dL', 'opis': 'Wolna tyroksyna'},
    
    # === MARKERY ZAPALNE ===
    'CRP': {'min': 0, 'max': 3.0, 'jednostka': 'mg/L', 'opis': 'Białko C-reaktywne'},
    'ESR': {'min': 0, 'max': 20, 'jednostka': 'mm/h', 'opis': 'Opadanie krwinek czerwonych'},
    'PCT': {'min': 0, 'max': 0.25, 'jednostka': 'ng/mL', 'opis': 'Prokalcytonina'},
    
    # === KOAGULOGRAM ===
    'PT': {'min': 10, 'max': 14, 'jednostka': 's', 'opis': 'Czas protrombinowy'},
    'INR': {'min': 0.8, 'max': 1.2, 'jednostka': '', 'opis': 'Międzynarodowy współczynnik normalizujący'},
    'APTT': {'min': 25, 'max': 35, 'jednostka': 's', 'opis': 'Czas tromboplastyny częściowej'},
    'Fibrinogen': {'min': 200, 'max': 400, 'jednostka': 'mg/dL', 'opis': 'Fibrynogen'},
    'D-dimer': {'min': 0, 'max': 500, 'jednostka': 'ng/mL', 'opis': 'D-dimer'},
    
    # === WITAMINY ===
    'VITAMIN_D': {'min': 20, 'max': 50, 'jednostka': 'ng/mL', 'opis': '25-OH-Witamina D'},
    
    # === HORMONY I REGULATORY ===
    'ALDOSTERON': {'min': 1.76, 'max': 23.2, 'jednostka': 'ng/dl', 'opis': 'Aldosteron (norma w spoczynku)'},
    'C_PEPTYD': {'min': 0.78, 'max': 5.19, 'jednostka': 'ng/ml', 'opis': 'C-peptyd'},
    
    # === PARAMETRY NERKOWE ===
    'MIKROALBUMINURIA': {'min': 0, 'max': 30, 'jednostka': 'mg/g kreat', 'opis': 'Mikroalbuminuria (wskaźnik ACR)'},
    'WAPN_SKORYGOWANY': {'min': 8.8, 'max': 10.6, 'jednostka': 'mg/dl', 'opis': 'Wapń skorygowany'},
    
    # === MARKERY ZAPALNE ROZSZERZONE ===
    'OB': {'min': 1, 'max': 10, 'jednostka': 'mm/h', 'opis': 'Opadanie krwinek czerwonych (OB)'},
    
    # === LIPIDOGRAM ROZSZERZONY ===
    'LDL_BEZPOSREDNI': {'min': 0, 'max': 115, 'jednostka': 'mg/dl', 'opis': 'Cholesterol LDL bezpośredni'},
    
    # === ROZMAZ MIKROSKOPOWY ===
    'GRANULOCYTY_KWASOCHLONNE': {'min': 1, 'max': 7, 'jednostka': '%', 'opis': 'Granulocyty kwasochłonne (eozynofile)'},
    'GRANULOCYTY_SEGMENTOWANE': {'min': 40, 'max': 70, 'jednostka': '%', 'opis': 'Granulocyty obojetnochłonne segmentowane'},
    'GRANULOCYTY_PALECZKOWATE': {'min': 1, 'max': 6, 'jednostka': '%', 'opis': 'Granulocyty obojętnochłonne pałeczkowate'},
    'LIMFOCYTY_ROZMAZ': {'min': 20, 'max': 45, 'jednostka': '%', 'opis': 'Limfocyty w rozmazie'},
    'MONOCYTY_ROZMAZ': {'min': 0, 'max': 10, 'jednostka': '%', 'opis': 'Monocyty w rozmazie'},
    'METAMIELOCYTY': {'min': 0, 'max': 1, 'jednostka': '%', 'opis': 'Metamielocyty obojętnochłonne'},
    'MIELOCYTY': {'min': 0, 'max': 0, 'jednostka': '%', 'opis': 'Mielocyty'},
    
    # === POZOSTAŁE PARAMETRY ===
    'RENINA': {'min': 2.8, 'max': 39.9, 'jednostka': 'uIU/ml', 'opis': 'Stężenie reniny'},
    'LIPOPROTEIN_A': {'min': 0, 'max': 0.3, 'jednostka': 'g/l', 'opis': 'Lipoproteina (a)'},
    
    # === MORFOLOGIA SZCZEGÓŁOWA ===
    'EOSINOPHILS': {'min': 1, 'max': 4, 'jednostka': '%', 'opis': 'Eozynofile'},
    
    # === HEMOGLOBINA GLIKOWANA ===
    'HBA1C': {'min': 4.4, 'max': 5.7, 'jednostka': '%', 'opis': 'Hemoglobina glikowana A1c'},
    
    # === BADANIA WIRUSOLOGICZNE ===
    'CMV_DNA': {'min': 0, 'max': 34.5, 'jednostka': 'IU/mL', 'opis': 'CMV-DNA PCR (negatywny <34.5 IU/mL)'},
    
    # === PARAMETRY OPISOWE W MOCZU ===
    'GLUKOZA_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecna', 'opis': 'Glukoza w moczu'},
    'BIAŁKO_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecne', 'opis': 'Białko w moczu'},
    'KETONY_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecne', 'opis': 'Ketony w moczu'},
    'AZOTYNY_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecne', 'opis': 'Azotyny w moczu'},
    'KREW_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecna', 'opis': 'Krew w moczu'},
    'BILIRUBINA_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecna', 'opis': 'Bilirubina w moczu'},
    'UROBILINOGEN_MOCZ': {'typ': 'opisowy', 'norma': 'w normie', 'opis': 'Urobilinogen w moczu'},
    'LEUKOCYTY_MOCZ': {'typ': 'opisowy', 'norma': 'nieobecne', 'toleruje': ['ślad'], 'opis': 'Leukocyty w moczu'},
    'PRZEJRZYSTOŚĆ_MOCZ': {'typ': 'opisowy', 'norma': 'przejrzysty', 'toleruje': ['klarowny'], 'opis': 'Przejrzystość moczu'},
}

def czy_parametr_z_moczu(nazwa_parametru, badanie_kontekst=None):
    """
    Sprawdza czy parametr dotyczy moczu na podstawie kontekstu
    
    Args:
        nazwa_parametru: nazwa parametru
        badanie_kontekst: nazwa badania/sekcji w której występuje parametr
    """
    nazwa_lower = nazwa_parametru.lower()
    
    # Sprawdź bezpośrednio w nazwie parametru
    mocz_wskazniki_w_nazwie = ['mocz', 'urine', 'badanie moczu', 'ogólne badanie moczu']
    if any(wskaznik in nazwa_lower for wskaznik in mocz_wskazniki_w_nazwie):
        return True
    
    # Sprawdź kontekst badania
    if badanie_kontekst:
        badanie_lower = badanie_kontekst.lower()
        mocz_wskazniki_w_badaniu = ['mocz', 'urine', 'badanie ogólne moczu', 'mocz - badanie ogólne']
        if any(wskaznik in badanie_lower for wskaznik in mocz_wskazniki_w_badaniu):
            return True
    
    return False

def ocen_parametr_opisowy(norma, wartosc):
    """
    Ocenia parametr opisowy (typu 'nieobecna', 'ślad' itp.)
    
    Args:
        norma: słownik z normą opisową
        wartosc: wartość do oceny (str)
    
    Returns:
        tuple: (status, uwagi)
    """
    wartosc_lower = str(wartosc).lower().strip()
    norma_oczekiwana = norma['norma'].lower()
    
    # Sprawdź czy wartość jest zgodna z normą
    if wartosc_lower == norma_oczekiwana:
        return 'w_normie', f'Wartość "{wartosc}" zgodna z normą "{norma["norma"]}"'
    
    # Sprawdź czy wartość jest w tolerowanych wartościach
    tolerowane = norma.get('toleruje', [])
    if wartosc_lower in [t.lower() for t in tolerowane]:
        return 'w_normie', f'Wartość "{wartosc}" w tolerowanym zakresie'
    
    # Wartość nieprawidłowa
    return 'nieprawidłowe', f'Wartość "{wartosc}" nieprawidłowa (norma: "{norma["norma"]}")'

class MedicalNormsAnalyzer:
    """Klasa do analizy parametrów medycznych względem norm referencyjnych"""
    
    def __init__(self):
        self.normy = NORMY_REFERENCYJNE
    
    def czy_parametr_medyczny(self, parametr: str, wynik: str) -> bool:
        """
        Sprawdza czy to rzeczywisty parametr medyczny do analizy
        Filtruje tylko parametry z wartościami numerycznymi i jednostkami
        """
        # Pomiń puste wyniki
        if not wynik or wynik.strip() == '':
            return False
            
        # Pomiń parametry opisowe/logiczne
        opisowe_slowa = [
            'aparat', 'urządzenie', 'sposób', 'metoda', 'technika', 'procedura',
            'operator', 'opis', 'uwagi', 'komentarz', 'zalecenia', 'wnioski',
            'do dializy', 'aparatu', 'brak', 'dostępny', 'używany', 'stosowany'
        ]
        
        parametr_lower = parametr.lower()
        wynik_lower = wynik.lower()
        
        # Jeśli nazwa parametru zawiera słowa opisowe - pomiń
        if any(slowo in parametr_lower for slowo in opisowe_slowa):
            return False
            
        # Jeśli wynik zawiera tylko tekst opisowy - pomiń  
        if any(slowo in wynik_lower for slowo in ['brak', 'nie', 'tak', 'obecny', 'nieobecny']):
            # Wyjątek: jeśli jest też liczba, może to być parametr
            if not re.search(r'\d', wynik):
                return False
        
        # Sprawdź czy zawiera jednostki medyczne
        jednostki_medyczne = [
            'mg', 'ml', 'mmol', 'g/dl', 'g/l', '%', '/min', 'cm', 'mm',
            'vol%', 'u/l', 'iu/l', 'ng/ml', 'pg/ml', 'miu/l', 'ng/dl',
            'mmhg', 'fl', 'pg', 's', 'h', '10³', '10⁶', 'μl'
        ]
        
        # Sprawdź czy wynik zawiera jednostkę
        ma_jednostke = any(jednostka in wynik_lower for jednostka in jednostki_medyczne)
        
        # Sprawdź czy zawiera wartość numeryczną
        ma_liczbe = self.wyciagnij_wartosc_numeryczna(wynik) is not None
        
        # Parametr jest medyczny jeśli ma liczbę I jednostkę, LUB jest w naszej bazie norm
        parametr_znorm = self.znormalizuj_nazwe_parametru(parametr)
        w_bazie_norm = parametr_znorm in self.normy
        
        return (ma_liczbe and ma_jednostke) or w_bazie_norm
    
    def wyciagnij_wartosc_numeryczna(self, wynik_str: str) -> Optional[float]:
        """
        Wyciąga wartość numeryczną z tekstu wyniku
        Obsługuje różne formaty: '5.2', '5,2', '< 0.1', '> 10', '15-20'
        """
        if not wynik_str or wynik_str.strip() == '':
            return None
            
        # Czyści tekst z niepotrzebnych znaków
        tekst = wynik_str.strip().replace(',', '.')
        
        # Wzorce do wykrywania liczb
        wzorce = [
            r'(\d+\.?\d*)',  # normalna liczba
            r'<\s*(\d+\.?\d*)',  # < wartość
            r'>\s*(\d+\.?\d*)',  # > wartość  
            r'(\d+\.?\d*)\s*-\s*\d+\.?\d*',  # zakres - bierze pierwszą wartość
        ]
        
        for wzorzec in wzorce:
            match = re.search(wzorzec, tekst)
            if match:
                try:
                    return float(match.group(1))
                except:
                    continue
                    
        return None
    
    def diagnozuj_nierozpoznany_parametr(self, parametr: str) -> Dict:
        """
        Analizuje nierozpoznany parametr i sugeruje możliwe przyczyny
        Pomaga w debugowaniu i usprawnianiu systemu
        """
        analiza = {
            'parametr_oryginalny': parametr,
            'parametr_znormalizowany': self.znormalizuj_nazwe_parametru(parametr),
            'możliwe_przyczyny': [],
            'sugestie': []
        }
        
        # Sprawdź różne potencjalne problemy
        if any(char in parametr for char in ['(', ')', '[', ']']):
            analiza['możliwe_przyczyny'].append("Zawiera nawiasy - może wymagać specjalnej obsługi")
            
        if ' - ' in parametr or ' / ' in parametr:
            analiza['możliwe_przyczyny'].append("Zawiera separatory - może wymagać mapowania")
            
        if any(word in parametr.lower() for word in ['w surowicy', 'w osoczu', 'całkowity', 'wolny']):
            analiza['możliwe_przyczyny'].append("Zawiera określenia dodatkowe")
            
        if parametr.isupper():
            analiza['możliwe_przyczyny'].append("Wszystkie wielkie litery - może być skrótem")
            
        if any(char.isdigit() for char in parametr):
            analiza['możliwe_przyczyny'].append("Zawiera cyfry - może być specjalistycznym testem")
            
        # Sugestie poprawek
        if not analiza['możliwe_przyczyny']:
            analiza['sugestie'].append("Dodaj mapowanie w znormalizuj_nazwe_parametru()")
        else:
            analiza['sugestie'].append("Sprawdź czy parametr wymaga specjalnej obsługi")
            
        return analiza

    def znormalizuj_nazwe_parametru(self, parametr: str) -> str:
        """
        Normalizuje nazwę parametru aby lepiej dopasować do norm
        Zachowuje ważne nawiasy dla parametrów gazometrycznych i parametrów RBC
        """
        parametr_oryginalny = parametr.strip()
        
        # Mapowanie specjalnych przypadków - sprawdź NAJPIERW z oryginalnymi nawiasami
        mapowanie = {
            # === PODSTAWOWE PARAMETRY ===
            'Częstość': 'HR',
            'LVEF (Auto EF BIP)': 'LVEF',
            'Glucose': 'Glu',
            'Hemoglobin': 'Hb',
            'Hematocrit': 'Ht',
            'Leukocytes': 'WBC',
            'Erythrocytes': 'RBC',
            'Platelets': 'PLT',
            
            # === PARAMETRY POLSKIE ===
            'Bilirubina całkowita': 'TotalBilirubin',
            'Kreatynina w surowicy': 'Creatinine',
            'Kreatynina w surowicy.': 'Creatinine',  # z kropką
            'KREATYNINA W SUROWICY': 'Creatinine',   # wielkie litery
            'KREATYNINA W SUROWICY.': 'Creatinine',  # wielkie litery z kropką
            'Kreatynina w osoczu': 'Creatinine',     # wariant materiału
            'KREATYNINA W OSOCZU': 'Creatinine',     # wariant materiału wielkie litery
            'KREATYNINA': 'Creatinine',
            'ALAT': 'ALT',
            'ASPAT': 'AST',
            'CK - kinaza kreatynowa': 'CK',
            'WAPŃ CAŁKOWITY': 'WAPN',
            'MOCZNIK': 'Urea',
            'TRÓJGLICERYDY': 'Triglycerides',
            'Cholesterol LDL': 'LDL',
            'CHOLESTEROL LDL': 'LDL',
            'Cholesterol  LDL': 'LDL',  # z podwójną spacją
            'CHOLESTEROL_LDL': 'LDL',
            'LDL-CHOLESTEROL': 'LDL',
            'CHOLESTEROL HDL': 'HDL',
            'CHOLESTEROL CAŁKOWITY': 'Cholesterol',
            'Amylaza w surowicy': 'AMYLAZA',
            'NT-proBNP': 'NTPROBNP',
            'Hemoglobin': 'Hb',
            'Hematocrit': 'Ht',
            'Leukocytes': 'WBC',
            'Erythrocytes': 'RBC',
            'Platelets': 'PLT',
            
            # === PARAMETRY POLSKIE ===
            'Bilirubina całkowita': 'TotalBilirubin',
            'Kreatynina w surowicy': 'Creatinine',
            'Kreatynina w surowicy.': 'Creatinine',  # z kropką
            'KREATYNINA W SUROWICY': 'Creatinine',   # wielkie litery
            'KREATYNINA W SUROWICY.': 'Creatinine',  # wielkie litery z kropką
            'Kreatynina w osoczu': 'Creatinine',     # wariant materiału
            'KREATYNINA W OSOCZU': 'Creatinine',     # wariant materiału wielkie litery
            'KREATYNINA': 'Creatinine',
            'ALAT': 'ALT',
            'ASPAT': 'AST',
            'CK - kinaza kreatynowa': 'CK',
            'WAPŃ CAŁKOWITY': 'WAPN',
            'MOCZNIK': 'Urea',
            'TRÓJGLICERYDY': 'Triglycerides',
            'Cholesterol LDL': 'LDL',
            'CHOLESTEROL LDL': 'LDL',
            'Cholesterol  LDL': 'LDL',  # z podwójną spacją
            'CHOLESTEROL_LDL': 'LDL',
            'LDL-CHOLESTEROL': 'LDL',
            'CHOLESTEROL HDL': 'HDL',
            'CHOLESTEROL CAŁKOWITY': 'Cholesterol',
            'Amylaza w surowicy': 'AMYLAZA',
            'NT-proBNP': 'NTPROBNP',
            'D-DIMERY': 'DDIMER',
            'GGTP': 'GGT',
            'CRP ULTRACZUŁE': 'CRP',
            'ŻELAZO': 'IRON',
            'FERRYTYNA': 'FERRITIN',
            'MAGNEZ': 'MAGNESIUM',
            'FIBRYNOGEN - AKTYWNOŚĆ': 'FIBRINOGEN_GL',
            'Wysycenie (saturacja) transferyny': 'TSAT',
            'Wysycenie transferyny': 'TSAT',
            'TACROLIMUS': 'TACRO',
            'Kwas mykofenolowy (test MPAT)': 'MPA',
            'Kwas mykofenolowy': 'MPA',
            'PROKALCYTONINA': 'PCT',
            'Albumina': 'Albumin',
            'PT AKTYWNOŚĆ': 'PT_ACT',
            'PT AKTYWNOŚĆ': 'PT_ACT',
            'AKTYWNOŚĆ': 'PT_ACT',  # Dodane - parametr występujący jako sama "AKTYWNOŚĆ"
            'Aktywność': 'PT_ACT',  # Dodane - parametr występujący jako sama "Aktywność"
            'FIBRYNOGEN AKTYWNOŚĆ': 'FIBRINOGEN_ACT',
            
            # === NOWE PARAMETRY ===
            'BIAŁKO CAŁKOWITE': 'TotalProtein',
            'KWAS MOCZOWY': 'URIC_ACID',
            'LIPAZA': 'LIPAZA',
            'FOSFATAZA ALKALICZNA': 'FOSFATAZA_ALKALICZNA',
            'TSH 3-cia generacja': 'TSH_3GEN',
            'FT 3': 'FT3',
            'FT 4': 'FT4',
            '25-OH-WITAMINA D': 'VITAMIN_D',
            'EOZYNOFILE': 'EOSINOPHILS',
            'CMV-DNA MET. PCR W OSOCZU': 'CMV_DNA',
            'CMV-DNA  MET. PCR W OSOCZU': 'CMV_DNA',  # Wersja z podwójną spacją
            
            # === HEMOGLOBINA GLIKOWANA - RÓŻNE WARIANTY ===
            'Hemoglobina glik. A1c': 'HBA1C',
            'HEMOGLOBINA GLIK. A1C': 'HBA1C',
            
            # === NOWE PARAMETRY Z PLIKU 16.09.2025 ===
            'Aldosteron Stężenie': 'ALDOSTERON',
            'ALDOSTERON STĘŻENIE': 'ALDOSTERON',
            'C-PEPTYD': 'C_PEPTYD',
            'Cholesterol  LDL bezpośredni': 'LDL_BEZPOSREDNI',
            'CHOLESTEROL  LDL BEZPOŚREDNI': 'LDL_BEZPOSREDNI',
            'OB': 'OB',
            'Mocz: mikroalbuminuria (ilościowo)': 'MIKROALBUMINURIA',
            'WAPŃ SKORYGOWANY': 'WAPN_SKORYGOWANY',
            'Granulocyty kwasochłonne': 'GRANULOCYTY_KWASOCHLONNE',
            'Granulocyty obojetnochłonne segmentowane': 'GRANULOCYTY_SEGMENTOWANE',
            'Granulocyty obojętnochłonne pałeczkowate': 'GRANULOCYTY_PALECZKOWATE',
            'Limfocyty': 'LIMFOCYTY_ROZMAZ',  # w rozmazie mikroskopowym
            'Monocyty': 'MONOCYTY_ROZMAZ',    # w rozmazie mikroskopowym
            'Metamielocyty obojętnochłonne': 'METAMIELOCYTY',
            'Mielocyty': 'MIELOCYTY',
            'Stężenie Reniny': 'RENINA',
            'RENINA STĘŻENIE': 'RENINA',
            'Lp(a) Lipoproteina (a)': 'LIPOPROTEIN_A',
            'LP(A) LIPOPROTEINA (A)': 'LIPOPROTEIN_A',
            'Erytrocyty': 'ERYTROCYTY',  # w rozmazie - mapuj na standardowe erytrocyty
            'Mocz: mikroalbuminuria (ilościowo)': 'MIKROALBUMINURIA',
            'MOCZ: MIKROALBUMINURIA (ILOŚCIOWO)': 'MIKROALBUMINURIA',
            'HbA1c': 'HBA1C',
            'HBA1C': 'HBA1C',
            'Hemoglobina glikowana': 'HBA1C',
            'Hemoglobina A1c': 'HBA1C',
            'A1C': 'HBA1C',
            
            # === NIEDOJRZAŁE GRANULOCYTY - RÓŻNE WARIANTY ===
            'NIEDOJRZAŁE GRANULOCYTY (meta-,mielo-,promielocyt)': 'IMMATURE_GRANULOCYTES',
            'NIEDOJRZAŁE GRANULOCYTY# (meta-,mielo-,promielocyt)': 'IMMATURE_GRANULOCYTES_ABS',
            'NIEDOJRZAŁE GRANULOCYTY': 'IMMATURE_GRANULOCYTES',
            'NIEDOJRZAŁE GRANULOCYTY#': 'IMMATURE_GRANULOCYTES_ABS',
            'GRANULOCYTY NIEDOJRZAŁE': 'IMMATURE_GRANULOCYTES',
            'GRANULOCYTY NIEDOJRZAŁE#': 'IMMATURE_GRANULOCYTES_ABS',
            'IMMATURE GRANULOCYTES': 'IMMATURE_GRANULOCYTES',
            'IMMATURE GRANULOCYTES#': 'IMMATURE_GRANULOCYTES_ABS',
            
            # === WARIANTY Z RÓŻNYMI SEPARATORAMI ===            # === PARAMETRY ANGIELSKIE ===
            'BILIRUBIN TOTAL': 'TotalBilirubin',
            'TOTAL BILIRUBIN': 'TotalBilirubin',
            'CREATININE': 'Creatinine',
            'CREATININE SERUM': 'Creatinine',
            'UREA': 'Urea',
            'UREA NITROGEN': 'Urea',
            'C-REACTIVE PROTEIN': 'CRP',
            'CRP': 'CRP',
            'IRON': 'IRON',
            'FERRITIN': 'FERRITIN',
            'MAGNESIUM': 'MAGNESIUM',
            'TRANSFERRIN SATURATION': 'TSAT',
            'ALBUMIN': 'Albumin',
            'PROCALCITONIN': 'PCT',
            
            # === WARIANTY Z RÓŻNYMI SEPARATORAMI ===
            'Bilirubin-total': 'TotalBilirubin',
            'Kreatynina-surowica': 'Creatinine',
            'CRP-ultraczule': 'CRP',
            'NT_proBNP': 'NTPROBNP',
            'D_DIMERS': 'DDIMER',
            
            # === NOWE PARAMETRY Z PLIKU 16.09.2025 ===
            'Aldosteron Stężenie': 'ALDOSTERON',
            'ALDOSTERON STĘŻENIE': 'ALDOSTERON',
            'C-PEPTYD': 'C_PEPTYD',
            'Cholesterol  LDL bezpośredni': 'LDL_BEZPOSREDNI',
            'CHOLESTEROL  LDL BEZPOŚREDNI': 'LDL_BEZPOSREDNI',
            'OB': 'OB',
            'Mocz: mikroalbuminuria (ilościowo)': 'MIKROALBUMINURIA',
            'WAPŃ SKORYGOWANY': 'WAPN_SKORYGOWANY',
            'Granulocyty kwasochłonne': 'GRANULOCYTY_KWASOCHLONNE',
            'Granulocyty obojetnochłonne segmentowane': 'GRANULOCYTY_SEGMENTOWANE',
            'Granulocyty obojętnochłonne pałeczkowate': 'GRANULOCYTY_PALECZKOWATE',
            'Limfocyty': 'LIMFOCYTY_ROZMAZ',  # w rozmazie mikroskopowym
            'Monocyty': 'MONOCYTY_ROZMAZ',    # w rozmazie mikroskopowym
            'Metamielocyty obojętnochłonne': 'METAMIELOCYTY',
            'Mielocyty': 'MIELOCYTY',
            'Stężenie Reniny': 'RENINA',
            'RENINA STĘŻENIE': 'RENINA',
            'Lp(a) Lipoproteina (a)': 'LIPOPROTEIN_A',
            'LP(A) LIPOPROTEINA (A)': 'LIPOPROTEIN_A',
            'Erytrocyty': 'ERYTROCYTY',  # w rozmazie - mapuj na standardowe erytrocyty
            
            # === PARAMETRY MOCZU ===
            'glukoza [badanie moczu]': 'GLUKOZA_MOCZ',
            'glukoza (badanie moczu)': 'GLUKOZA_MOCZ',
            'białko [badanie moczu]': 'BIAŁKO_MOCZ',
            'białko (badanie moczu)': 'BIAŁKO_MOCZ',
            'leukocyty [badanie moczu]': 'LEUKOCYTY_MOCZ',
            'leukocyty (badanie moczu)': 'LEUKOCYTY_MOCZ',
            'krew [badanie moczu]': 'KREW_MOCZ',
            'krew (badanie moczu)': 'KREW_MOCZ',
            'ketony [badanie moczu]': 'KETONY_MOCZ',
            'ketony (badanie moczu)': 'KETONY_MOCZ',
            'azotyny [badanie moczu]': 'AZOTYNY_MOCZ',
            'azotyny (badanie moczu)': 'AZOTYNY_MOCZ',
            'bilirubina [badanie moczu]': 'BILIRUBINA_MOCZ',
            'bilirubina (badanie moczu)': 'BILIRUBINA_MOCZ',
            'urobilinogen [badanie moczu]': 'UROBILINOGEN_MOCZ',
            'urobilinogen (badanie moczu)': 'UROBILINOGEN_MOCZ',
            'przejrzystość [badanie moczu]': 'PRZEJRZYSTOŚĆ_MOCZ',
            'przejrzystość (badanie moczu)': 'PRZEJRZYSTOŚĆ_MOCZ',
            
            # === PODSTAWOWE PARAMETRY KRWI ===
            'glukoza': 'GLUKOZA',
            'GLUKOZA': 'GLUKOZA',
        }
        
        # Sprawdź najpierw mapowanie z oryginalną nazwą (z nawiasami)
        if parametr_oryginalny in mapowanie:
            return mapowanie[parametr_oryginalny]
        
        # Jeśli nie ma mapowania, usuń nawiasy i spróbuj ponownie
        parametr_bez_nawiasow = parametr_oryginalny
        
        # Nie usuwaj nawiasów dla parametrów specjalnych 
        # - gazometria: (P), (P,st), (B), (7.4), (A-a,T ), (a)/FO2(I), (I)
        # - parametry RBC: ( erytrocyty hyperchromiczne), ( erytrocyty hypochromiczne)
        parametry_specjalne = ['(P)', '(P,st)', '(B)', '(7.4)', '(A-a,T )', '(a)/FO2(I)', '(I)', 
                              '( erytrocyty hyperchromiczne)', '( erytrocyty hypochromiczne)']
        
        if not any(spec in parametr_oryginalny for spec in parametry_specjalne):
            # Usuń tylko opisowe nawiasy
            parametr_bez_nawiasow = re.sub(r'\s*\([^)]*\)', '', parametr_oryginalny)
            parametr_bez_nawiasow = parametr_bez_nawiasow.strip()
        
        # Usuń interpunkcję na końcu (kropki, przecinki, etc.)
        parametr_bez_nawiasow = re.sub(r'[.,;:!?]+$', '', parametr_bez_nawiasow).strip()
        
        # Sprawdź mapowanie z nazwą bez nawiasów
        return mapowanie.get(parametr_bez_nawiasow, parametr_bez_nawiasow)
    
    def oceń_parametr(self, parametr: str, wynik: str, badanie_kontekst: str = None) -> Dict:
        """
        Ocenia pojedynczy parametr względem norm referencyjnych
        
        Args:
            parametr: nazwa parametru
            wynik: wynik badania
            badanie_kontekst: nazwa badania/sekcji (opcjonalnie)
        
        Returns:
            Dict z kluczami:
            - 'parametr': nazwa parametru
            - 'wynik': oryginalny wynik
            - 'wartosc': wartość numeryczna lub None
            - 'norma': norma referencyjna lub None
            - 'ocena': 'za_niskie'/'norma'/'za_wysokie'/'nieprawidłowe'/'brak_norm'
            - 'status_class': klasa CSS do kolorowania
            - 'opis': opis parametru
        """
        parametr_znorm = self.znormalizuj_nazwe_parametru(parametr)
        
        # Sprawdź czy jest to parametr z moczu (kontekst ważny dla glukozy, białka itp.)
        parametr_z_moczu = czy_parametr_z_moczu(parametr, badanie_kontekst)
        if parametr_z_moczu:
            klucz_mocz = parametr_znorm + '_MOCZ'
            if klucz_mocz in self.normy:
                parametr_znorm = klucz_mocz
        
        wartosc = self.wyciagnij_wartosc_numeryczna(wynik)
        
        wyniki = {
            'parametr': parametr,
            'wynik': wynik,
            'wartosc': wartosc,
            'norma': None,
            'ocena': 'nie_określono',
            'status_class': 'no-norm',
            'opis': 'Nie określono norm referencyjnych'
        }
        
        # Sprawdź czy mamy normę dla tego parametru
        if parametr_znorm in self.normy:
            norma = self.normy[parametr_znorm]
            wyniki['norma'] = norma
            wyniki['opis'] = norma['opis']
            
            # Obsługa norm opisowych
            if norma.get('typ') == 'opisowy':
                status, uwagi = ocen_parametr_opisowy(norma, wynik)
                wyniki['ocena'] = status
                wyniki['opis'] = uwagi
                if status == 'w_normie':
                    wyniki['status_class'] = 'normal'
                elif status == 'nieprawidłowe':
                    wyniki['status_class'] = 'incorrect'
                else:
                    wyniki['status_class'] = 'no-value'
            elif wartosc is not None:
                # Obsługa norm numerycznych
                if wartosc < norma['min']:
                    wyniki['ocena'] = 'za_niskie'
                    wyniki['status_class'] = 'below-norm'
                elif wartosc > norma['max']:
                    wyniki['ocena'] = 'za_wysokie'
                    wyniki['status_class'] = 'above-norm'
                else:
                    wyniki['ocena'] = 'norma'
                    wyniki['status_class'] = 'normal'
            else:
                wyniki['ocena'] = 'brak_wartosci'
                wyniki['status_class'] = 'no-value'
        
        return wyniki
    
    def analizuj_wszystkie_parametry(self, parametry_lista: List[Dict]) -> List[Dict]:
        """
        Analizuje listę parametrów laboratoryjnych
        Filtruje tylko rzeczywiste parametry medyczne
        
        Args:
            parametry_lista: Lista dictów z kluczami 'parametr', 'wynik', 'data', 'badanie'
            
        Returns:
            Lista dictów z oceną każdego parametru (tylko rzeczywiste parametry medyczne)
        """
        wyniki = []
        
        # Profesjonalne logowanie statystyk
        total_params = len(parametry_lista)
        recognized_params = 0
        unrecognized_params = []
        
        for param in parametry_lista:
            # FILTR: sprawdź czy to rzeczywisty parametr medyczny
            if not self.czy_parametr_medyczny(param['parametr'], param['wynik']):
                continue  # Pomiń parametry opisowe/logiczne
                
            # Przekaż kontekst badania do oceny parametru
            badanie_kontekst = param.get('badanie', None)
            ocena = self.oceń_parametr(param['parametr'], param['wynik'], badanie_kontekst)
            
            # Statystyki rozpoznawalności
            if ocena['norma']:
                recognized_params += 1
            else:
                unrecognized_params.append(param['parametr'])
            
            # Dodaj dodatkowe informacje z oryginalnego parametru
            ocena.update({
                'data': param['data'],
                'badanie': param['badanie']
            })
            wyniki.append(ocena)
        
        # Dodaj metadane o jakości rozpoznawania dla profesjonalnego użytku
        if hasattr(self, '_ostatni_raport_jakosci'):
            del self._ostatni_raport_jakosci
            
        self._ostatni_raport_jakosci = {
            'total_parametrów': len(wyniki),
            'rozpoznane': recognized_params,
            'nierozpoznane': len(unrecognized_params),
            'procent_rozpoznania': (recognized_params / len(wyniki) * 100) if wyniki else 0,
            'nierozpoznane_parametry': unrecognized_params[:10],  # Pierwsze 10 dla analizy
            'timestamp': __import__('datetime').datetime.now().isoformat()
        }
        
        return wyniki
    
    def generuj_raport_jakosci(self) -> Dict:
        """
        Generuje profesjonalny raport jakości rozpoznawania parametrów
        Do użytku w analizie i doskonaleniu systemu
        """
        if not hasattr(self, '_ostatni_raport_jakosci'):
            return {'error': 'Brak danych - najpierw uruchom analizuj_wszystkie_parametry()'}
            
        raport = self._ostatni_raport_jakosci.copy()
        
        # Dodaj klasyfikację jakości
        procent = raport['procent_rozpoznania']
        if procent >= 95:
            raport['klasyfikacja_jakosci'] = 'DOSKONAŁA'
            raport['status'] = '🟢 System gotowy do produkcji'
        elif procent >= 90:
            raport['klasyfikacja_jakosci'] = 'BARDZO DOBRA'
            raport['status'] = '🟡 Możliwe drobne usprawnienia'
        elif procent >= 80:
            raport['klasyfikacja_jakosci'] = 'DOBRA'
            raport['status'] = '🟠 Wymaga usprawniń'
        else:
            raport['klasyfikacja_jakosci'] = 'WYMAGA POPRAWY'
            raport['status'] = '🔴 Znaczące braki w rozpoznawaniu'
            
        # Analiza nierozpoznanych parametrów
        if raport['nierozpoznane_parametry']:
            raport['analiza_problemów'] = []
            for param in raport['nierozpoznane_parametry']:
                analiza = self.diagnozuj_nierozpoznany_parametr(param)
                raport['analiza_problemów'].append({
                    'parametr': param,
                    'główne_przyczyny': analiza['możliwe_przyczyny'][:2]
                })
        
        return raport

    def get_statystyki_ocen(self, ocenione_parametry: List[Dict]) -> Dict:
        """
        Generuje statystyki ocen parametrów
        """
        liczniki = {
            'za_niskie': 0,
            'norma': 0,
            'za_wysokie': 0,
            'nie_określono': 0,
            'brak_wartosci': 0
        }
        
        for param in ocenione_parametry:
            ocena = param.get('ocena', 'brak_norm')
            if ocena in liczniki:
                liczniki[ocena] += 1
        
        return {
            'total': len(ocenione_parametry),
            'za_niskie': liczniki['za_niskie'],
            'norma': liczniki['norma'], 
            'za_wysokie': liczniki['za_wysokie'],
            'nie_określono': liczniki['nie_określono'],
            'brak_wartosci': liczniki['brak_wartosci'],
            'procent_nieprawidlowe': round(
                (liczniki['za_niskie'] + liczniki['za_wysokie']) / max(1, len(ocenione_parametry)) * 100, 1
            )
        }

if __name__ == "__main__":
    # Test systemu norm
    analyzer = MedicalNormsAnalyzer()
    
    # Przykładowe parametry do testowania
    test_parametry = [
        {'parametr': 'Hb', 'wynik': '10.5 g/dL', 'data': '2024-01-01', 'badanie': 'Morfologia'},
        {'parametr': 'LVEF (Auto EF BIP)', 'wynik': '62 %', 'data': '2024-01-01', 'badanie': 'ECHO'},
        {'parametr': 'Częstość', 'wynik': '75/min', 'data': '2024-01-01', 'badanie': 'EKG'},
        {'parametr': 'cGlu', 'wynik': '119 mg/dl', 'data': '2024-01-01', 'badanie': 'Gazometria'},
    ]
    
    oceny = analyzer.analizuj_wszystkie_parametry(test_parametry)
    
    print("=== TEST SYSTEMU NORM MEDYCZNYCH ===\n")
    for ocena in oceny:
        print(f"Parametr: {ocena['parametr']}")
        print(f"Wynik: {ocena['wynik']}")
        print(f"Ocena: {ocena['ocena']}")
        print(f"Opis: {ocena['opis']}")
        if ocena['norma']:
            print(f"Norma: {ocena['norma']['min']}-{ocena['norma']['max']} {ocena['norma']['jednostka']}")
        print("-" * 50)
    
    stats = analyzer.get_statystyki_ocen(oceny)
    print(f"\n=== STATYSTYKI ===")
    print(f"Łącznie parametrów: {stats['total']}")
    print(f"Za niskie: {stats['za_niskie']}")
    print(f"W normie: {stats['norma']}")
    print(f"Za wysokie: {stats['za_wysokie']}")
    print(f"Procent nieprawidłowych: {stats['procent_nieprawidlowe']}%")