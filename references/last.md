# Lastpfad und Werkzeugbahnen

- Verfolge die Kraft vom Angriffspunkt bis zur Befestigung. Berücksichtige Biegemoment F × senkrechter Hebelarm, Torsion, Stoß und dauerhafte Vorspannung. Lass lange, durchgehende Bahnen entlang der Hauptzugspannung laufen. Vermeide auf Schichttrennung belastete Laschen, Zapfen und Schraubdome. Prüfe nach jeder Drehung auch die zweite Belastungsrichtung.
- Vergrößere bei Biegung zuerst die wirksame Profilhöhe, schließe bei Torsion den Querschnitt oder ergänze Rippen. Entschärfe abrupte Querschnittswechsel. Verstärke Löcher mit umlaufendem Material, genügend Randabstand, breiter Auflage und Anbindung zur Wand. Vermeide eine dünne Sollbruchstelle am Ende einer Rippe.
- Dimensioniere mit der realen Linienbreite und dem Wandgenerator. Drei Bahnen à 0,42 mm ergeben grob 1,26 mm als Entwurfswert. Überlappung und variable Breite ändern das Ergebnis. Unterscheide durchgehende Bahnen einer dünnen Wand von der Anzahl der Wandlinien je Seite eines dicken Körpers. Prüfe Lücken, einzelne Restbahnen, Deckschichten und fehlende Details in der Vorschau.
- Begründe Wandzahl und Infill anhand der Funktion. Vergleiche bei einem Gehäuse beispielsweise zwei und drei Wandlinien. Prüfe höhere Werte lokal an Schrauben, Lagern oder Griffen. Mehr Infill kann Drucklasten und Deckflächen helfen. Prüfe zuerst, ob zusätzliche Außenbahnen oder ein besserer Querschnitt die Schwachstelle beheben. Behaupte keine Tragfähigkeit aus einem Slicer-Prozentwert.

## Schnelle Plausibilitätsrechnung

Nur für einen geraden, massiven, prismatischen Kragarm mit rechteckigem Querschnitt, kleiner Durchbiegung und Endkraft quer zur Achse. Setze L, Breite b und Dicke t in Biegerichtung in mm, F in N und E in N/mm² ein. Dann gelten als erste Abschätzung I = b t³ / 12, σ = 6 F L / (b t²) und δ = F L³ / (3 E I). Beim Vergleich unter gleicher **Kraft** reduziert höhere Dicke die Biegespannung. Bei einem vorgeschriebenen **Einrastweg** erhöht mehr Dicke die Randdehnung. Unterscheide diese Fälle ausdrücklich.

Beispiel für F = 10 N, L = 40 mm, b = 12 mm, t = 4 mm ergibt 400 Nmm und 12,5 MPa nominell. Das ist keine zulässige Spannung. Bei Hohlprofilen den realen tragenden Querschnitt aus den Bahnen bestimmen. Bei Kerben, Schichtzug, wechselnder Last oder Wärme sind material- und richtungsbezogene Daten bzw. belastete Proben erforderlich. Verwende keine pauschalen Festigkeitswerte für Filamentnamen.

Bei Standfüßen bilde das Auflagepolygon aus tatsächlichen Berührungspunkten. Prüfe um jede kritische Kippkante das rückstellende Moment aus Gewicht × horizontalem Schwerpunktabstand gegen Bedienkraft × Hebelarm, Kabelzug und bewegte Lasten. Prüfe zusätzlich Gleiten und elastisches Nachgeben. Berechne nötige Reserve aus den Einsatzbedingungen.

Bei einem Handgriff teste Zug, Verdrehung und seitliches Hebeln am Übergang. Lass eine Passschulter die Querkraft aufnehmen und sichere gegen Verdrehen. Ein Gewinde oder Schnapphaken zur axialen Sicherung muss nicht zugleich das Biegemoment aufnehmen. Prüfe, wie ein Versagen das gehaltene Gerät gefährdet.
