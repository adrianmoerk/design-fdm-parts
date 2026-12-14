# Optionales Ausgangsprofil

Ohne neuere Angaben als erste Vergleichsannahme verwenden: 0,4-mm-Düse und 0,20 mm Schichthöhe. Prüfe das tatsächlich geladene Drucker-, Düsen-, Platten- und Filamentprofil und ersetze diese Annahme für das jeweilige Zielsystem. Keine Abhängigkeit von bestimmter Software.

- Prüfe PLA für maßhaltige Anschauungs- und Passmuster bei moderaten Temperaturen, PETG für zähe Alltagsteile mit Blick auf Kriechen und Brücken. Prüfe ABS bei höherer Temperatur auf Verzug und Prozessanforderungen, Polyamid auf Feuchte und Maßänderung.
- Vergleiche PA12-CF und PET-CF für steife Teile anhand des konkreten Datenblatts, besonders bei Federwegen, Schichthaftung und Schlaglast. Prüfe Verschleißfestigkeit der Düse, freigegebenen Durchmesser, Trocknung und Zuführung vor der Auswahl. Keine pauschale Freigabe für 0,4 mm.
- Prüfe bei kritischen Lasten, Wärme, Elektrik oder möglichem Personenschaden die realen Betriebsgrenzen und geeignete Nachweise. Kennzeichne den Prototypstatus und offene Prüfungen.

## Profil gegen Realität prüfen

1. Vergleiche Drucker und Düsendurchmesser im Projekt mit dem aktiven Gerät. Gleiche Plattentyp, Filament, Materialzustand, Kühlung, Bett- und Düsentemperatur mit der realen Spule und dem freigegebenen Profil ab. Prüfe, ob Änderungen an Breite, Flow, erster Lage, XY-Kompensation oder Düsentyp alte Testergebnisse entwerten.
2. Prüfe pro Objekt die wirksamen Wandlinien, oberen und unteren Schalen, Infill, Naht, Support und Brim. Eine globale Einstellung kann durch Objektwerte oder Höhenbereiche ersetzt sein. Bei einem texturierten Bett die Oberflächenprägung an Führungen berücksichtigen.
3. Entscheide die Reihenfolge der Optimierung nach dem Zweck. Bei Passungen zunächst Geometrie, Messung und Kalibrierung, dann Kompensation. Bei Verzug Auflage, Masseverteilung und Prozess. Bei Bruch Lastpfad, Orientierung und Querschnitt vor globaler Füllung. Bei Zeitbedarf vergleiche Druckdauer und Gramm einschließlich Hilfen im gleichen Profil. Berücksichtige Nacharbeit und Fehlversuche.
4. Eine Warnung zur Betttemperatur im gespeicherten Projekt mit aktueller Platte, Materialdaten und tatsächlicher erster Lage abgleichen. Ändere keine Grenzwerte nur zum Unterdrücken einer Warnung. Prüfe die Neuberechnung und dokumentiere die Entscheidung.
