# Einheitliche Antwortdarstellung – dental emergencies / systemic diseases

Die Darstellung aller 160 Lektionen wurde an das bereits gelieferte deutsche Endodontie-Paket angeglichen.

1. In `lesson.json`, `question-bank.json` und `organized/chapters/*/lessons/*.json` enthält das Frage-`content` nur noch den Fragetext als `<p>`-Knoten samt Zeilenumbruch. Multiple-Choice-Optionen stehen ausschließlich unter `options`.
2. Das Feld `answer.content` enthält den fachlichen Erklärungstext als `<p>`-Knoten samt Zeilenumbruch. Richtige Auswahlmöglichkeiten bleiben in `answer.correctOptionKeys`, `answer.correctOptionTexts` und ihren Hashes.
3. Bei Buchstabenfragen bleibt die Lösung in `answer.correctText`, während `jumble.correctWord` wie in der Referenz leer ist. Zahl und Buchstaben aller Kacheln wurden gegen das Lösungswort geprüft.
4. `preview.html` aller Lektionen verwendet dieselbe CSS-Basis und denselben aufklappbaren Abschnitt `Richtige Antwort und Erklärung` wie die Endodontie-Referenz. Die Lösung wird nicht sofort in der Vorschau offengelegt.
5. ID, Fragetyp, deutscher Frage-/Optionstext, Korrektheitsschlüssel, Erklärungen, Bilder und Lehrtexte wurden nicht geändert. Nur redundante Darstellungsstrukturen, die Vorschauen und eine zusätzliche Dokumentation wurden angepasst.

**Prüfstatus:** Struktur und Datenkonsistenz geprüft. Fachliche Zweitprüfung der medizinischen Inhalte und tatsächlicher Import in das Dentora-Administrationssystem wurden nicht durchgeführt.
