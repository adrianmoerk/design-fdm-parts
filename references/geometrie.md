# Schichtweise konstruieren

Denke je Einzelteil in Druckkoordinaten mit Z nach oben. Gehe gedanklich oder im Schnitt vom Bett aufwärts. Wo beginnt jede neue Außenkontur? Jede Insel braucht Bettkontakt, eine tragende vorige Lage, eine tatsächlich verankerte Brücke oder geplanten Support. Ein späterer Zusammenschluss rettet einen schwebenden Anfang nicht.

| Befund | Konstruktive Antwort | Kontrolle |
| --- | --- | --- |
| Unterseite wächst nach außen | Beginne mit einer 45°-Fase oder steileren Rampe zur Bauplatte. Für eine weiche Kante schließe tangential einen Radius bis zur senkrechten Wand an. | Prüfe auch das flachste Segment und die Eckübergänge. Erhalte Auflage und Mindestwand. |
| Last trifft auf Kerbe oder Steg | Verrunde die Wurzel, verteile die Kraft mit auslaufender Rippe oder Dreiecksstütze. | Prüfe den Radius in Drucklage. Bei problematischer Unterseite lokal Rampe und Radius kombinieren. |
| Flacher Absatz | Drehe, ziehe eine schräge Stützwand bis zum Grundkörper oder teile an einer natürlichen Fuge. | Eine kleine Kantenfase lässt die restliche Decke frei stehen. Für 6 mm Ausladung braucht eine vollständige 45°-Rampe 6 mm Höhe. |
| Geschlossene Decke | Verkürze freie Strecken mit Rippen, Spitzdach, offenen Kanälen oder separatem Deckel. | Kontrolliere im Slicer die erste Brückenbahn, beide Auflager, Richtung und Durchhang bis zum Gegenstück. |
| Querloch | Erhalte den benötigten freien Kreis. Ergänze oben tangential ein Tropfendach oder eine kurze Brücke. | Bei Lager- und Dichtsitzen die Rundheit erhalten. Achse in Z legen, Bohrung teilen oder Bearbeitungszugabe vorsehen. |
| Kopfsenkung öffnet nach unten | Drehe das Teil oder konstruiere aufeinander aufbauende Brücken. Alternativ eine gezielt entfernbare Membran in einer realen Schichthöhe einplanen. | Die erste Bahn darf keinen Kreis in Luft beginnen. Prüfe plane Kopfauflage und beschreibe das Entfernen. |
| Gestützte Sicht- oder Passfläche | Verschiebe Trennfuge oder Kontakt auf zugängliche Nebenfläche. Nutze bei Bedarf abtrennbare Finnen mit stabilem Fuß und wenigen Kontaktstellen. | Prüfe Abbrechrichtung und Werkzeugraum. Weise Hilfsgeometrie, Brim und Slicer-Support separat aus. |

**Winkel prüfen.** Messe den Winkel α einer abwärts gerichteten Flanke zur horizontalen Platte. 90° ist eine Wand, 0° eine Decke. Manche Slicer verwenden die Gegenrichtung. Bei Schichthöhe h ist der seitliche Versatz h / tan(α). Bei 0,20 mm und 45° sind es 0,20 mm. Für 0,42 mm breite gleich ausgerichtete Bahnen verbleiben rechnerisch 0,22 mm Überdeckung. Das ist eine geometrische Abschätzung. Kühlung, Bahnenfolge, Geschwindigkeit, Material und Kurven entscheiden mit. Bei Unsicherheit steiler werden oder testen. Bewerte Brücken mit zwei Auflagern separat.

**Erste Lage und Verzug.** Plane eine stabile ebene Basis. Halte Naht und Elefantenfuß von Führungen fern. Nutze eine kleine Entlastungsfase nur mit ausreichender Restauflage. Prüfe bereits aktive Slicer-Kompensation. Entschärfe lange massive Zonen durch gleichmäßigere Wandstärken, verrundete Grundrisse und offene Rippen. Erhalte Bezugsflächen. Prüfe schmale Hochkantteile auf Schwingen und angehobene Ecken. Setze bei Bedarf lokale Haftlaschen oder Brim ein. Beim Schrägdruck Auflage und mögliche Düsenkollision durch hochgezogene Enden prüfen.

## Praktische Entscheidungen

- Für Ausladung a und freie Höhe H ist der maximal erreichbare Rampenwinkel zur Platte atan(H/a). Bei gefordertem Winkel α bleiben max(0, a − H/tan(α)) horizontal ungestützt. Bei 6 mm und 3 mm Höhe bleiben bei 45° genau 3 mm. Eine einseitig auskragende Lippe ist keine Brücke. Verlege die Fuge, drehe die Schiene, reduziere die Ausladung oder stütze zugänglich ab.
- Prüfe bei einem horizontalen Durchgang Ø D den freien Kreis im Schnitt. Für ein tangentiales Dach mit 45° treffen sich die Geraden bei Höhe (D/2) × √2 über dem Mittelpunkt. Die Zusatzhöhe ist (√2 − 1) × D/2. Bei Ø 8 mm sind das 1,657 mm. Prüfe die verbleibende Dachwand. Erhalte bei präzisen Sitzen den tragenden Bogen oder ändere das Fertigungsverfahren.
- Trenne einen optisch runden Außenrand vom funktionalen Bettkontakt. Eine kleine plane Standfläche mit kontrollierter Fase unter einem Radius vermeidet eine tangentiale erste Linie. Bei Griffen und Sichtteilen prüfe Lage der Naht, Haptik und sichtbaren Übergang an der Fuge.
- Vergleiche bei schwierigen Fällen flach, auf Kante und geteilt. Verwechsle eine Drehung in XY zur besseren Plattenausnutzung nicht mit dem Kippen der Schichten. Eine schmale Auflage kann trotz geringer Überhangfläche ausscheiden. Prüfe diagonale Flächen zusätzlich zu den sechs Hauptachsen.
- Kontrolliere im Slicer die erste Deckenbahn von Anfang bis Ende. Beide Enden müssen auf festem Material liegen. Prüfe Länge, Richtung, Kühlung und Durchhang anhand des Zielprofils. Lass bei einer eingesetzten Mutter Platz für Materialwulst und Brückendurchhang.
