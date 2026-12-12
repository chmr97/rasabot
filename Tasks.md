1. domain.yml

Angepasst

utter_greet lautet jetzt „Hello!“.
utter_goodbye lautet jetzt „Good bye and we hope to see you again.“
utter_iamabot lautet jetzt „I am a hotel feedback bot, powered by Rasa.“
carry_over_slots_to_new_session steht jetzt auf false. So wird das Sentiment eines alten Gesprächs nicht übernommen.

Ergänzt

Die Entity service für Dinge wie breakfast, WiFi, parking oder room.
Ein Mapping für den Slot service: Er wird jetzt aus der Entity service gefüllt. Den Slot gab es schon, aber die Entity fehlte.
utter_ask_feedback: „Could you please share your feedback on your stay in our hotel?“
utter_thank_you_feedback mit drei Versionen, abhängig vom Slot sentiment_type:
pos: „Thank you for your feedback! We are happy to serve you.“
neg: „Thank you for your feedback! We will try to improve our service.“
neu: „Thank you for taking the time to share your thoughts.“
Dazu eine Ersatzversion ohne Bedingung, falls kein Sentiment erkannt wird.

Gelöscht

Die Intents mood_user, affirm und deny.
Die Antworten utter_response_sentiment (mit dem Hundebild), utter_did_that_help, utter_bot_happy und utter_bot_sorry.
2. data/nlu.yml

Angepasst

version steht jetzt auf "3.1", vorher "3.2".
greet hat zusätzliche Hotel-Sätze, zum Beispiel „hello, I stayed at your hotel“.
Fehlerhafte Einrückungen bei den Kommentarzeilen sind korrigiert. Daran ist das Training vorher abgebrochen.
Alle #added-Kommentare sind entfernt, weil Rasa sie als Text mittrainiert hätte.
Bei [shower] und [light] war die Annotation unvollständig. Jetzt steht dort korrekt [shower](service) bzw. [light](service).

Ergänzt

Rund 47 Feedback-Sätze, verteilt auf positiv, neutral und negativ.
Die Services sind mit [...](service) markiert.

Gelöscht

Die Intents mood_user, affirm und deny. Vor allem mood_user hätte sich mit feedback überschnitten.
Ein doppelter Beispielsatz.
3. data/stories.yml

Angepasst

mood_user heißt jetzt feedback, utter_response_sentiment heißt jetzt utter_thank_you_feedback.
Nach utter_greet folgt utter_ask_feedback, und jede Story endet mit utter_goodbye.
In allen Stories steht jetzt slot_was_set.
Falsch eingerückte Stories sind korrigiert, und version steht auf "3.1".

Ergänzt

Varianten mit erkanntem Service:
happy path mit breakfast,
sad path mit WiFi,
neutral path mit parking.
Eine Story, in der sich der Gast nach dem Bot selbst verabschiedet.
interactive_story_2.
Insgesamt sind es jetzt 9 Stories.

Gelöscht

Die alte „sad path 2“ mit utter_did_that_help, affirm/deny und utter_bot_sorry.
4. data/rules.yml

Angepasst

version steht jetzt auf "3.1". Vorher hat Rasa die ganze Datei übersprungen.

Übrig geblieben sind nur die Rules für goodbye und bot_challenge. Den eigentlichen Gesprächsablauf steuern die Stories, so wie es die Aufgabe verlangt.

5. components/sentiment.py

Angepasst

Vorher hat die Komponente compound gelöscht und den größten der Werte pos/neu/neg genommen. Dadurch wurde zum Beispiel „terrible … rude“ als neutral erkannt (neu 0.534 gegen neg 0.466).
Die Entities anderer Komponenten werden jetzt nicht mehr überschrieben, sondern ergänzt.

Ergänzt

Beide Methoden werden berechnet:
ALT: größter der drei Werte,
NEU: compound, mit ≥ 0.05 für pos und ≤ −0.05 für neg.
Eine Log-Zeile mit allen VADER-Werten und dem Vergleich Sentiment OLD … | NEW ….
In der Ausgabe stehen zusätzlich sentiment_old, confidence_old, sentiment_new und compound.
Der Schalter USE_COMPOUND legt fest, welche Methode der Bot für seine Antwort verwendet.
6. Umgebung (keine Projektdateien)
nltk und das spaCy-Modell sind jetzt in der .venv installiert. Vorher waren sie im System-Python, und das Training ist mit No module named 'nltk' abgebrochen.
Rasa wurde dabei von 3.6.20 auf 3.6.21 aktualisiert.

Unverändert sind config.yml, credentials.yml, endpoints.yml, actions/ und der Mood-Bot.

Mögliche Verbesserungen

Sentiment-Erkennung

Hotel-Vokabular fehlt: VADER kennt Wörter wie „slow“, „limited“, „overpriced“ oder „noisy“ nicht, deshalb gilt „The WiFi was very slow.“ als neutral. Abhilfe schafft ein eigenes Wörterbuch, also VADER-Lexikon-Einträge wie sid.lexicon.update({"slow": -1.5, ...}), oder ein trainiertes Sentiment-Modell, zum Beispiel ein Transformer.
Gemischtes Feedback: „Parking was okay but the reception was rude“ ergibt nur ein Gesamtsentiment. Besser wäre ein Sentiment pro Service, also aspektbasierte Sentiment-Analyse.
Grenzwerte anpassen: „okay“ landet mit compound 0.23 bei pos. Mit ±0.3 statt ±0.05 würde „okay“ neutral.
Ironie und Verneinung: Sätze wie „Great, the shower was broken again“ erkennt VADER oft falsch.

Gesprächsablauf

Rückfrage vor der Verabschiedung: „Is there anything else you would like to share?“ (das Add-on).
Service in der Antwort nennen, aber nur wenn einer erkannt wurde. Dafür braucht es eine Custom Action, die prüft, ob der Slot gefüllt ist. Sonst steht in der Antwort „None“.
Bei negativem Feedback nachhaken, etwa mit „Would you like us to contact you?“, und eine Weiterleitung an einen Mitarbeiter anbieten.
Fallback für Unverständliches: Mit der FallbackClassifier-Komponente in config.yml antwortet der Bot bei niedriger Confidence mit „Sorry, I didn't understand that.“, statt zu raten.

Daten und Entities

Mehr Trainingssätze, vor allem neutrale, weil die am schwierigsten zu erkennen sind. Mit rasa interactive lassen sich außerdem echte Gespräche als Stories erzeugen.
Synonyme: „WiFi“, „wifi“, „internet“ und „wlan“ sollten auf denselben Wert abgebildet werden (synonym in der nlu.yml). Das erleichtert die Auswertung.
Weitere Entities wie rating (1–5) oder date (Aufenthaltsdatum), wie in der Aufgabe angedeutet.
Feedback speichern: Eine Custom Action könnte Sentiment, Service und Text in eine Datei oder Datenbank schreiben, damit das Hotel die Rückmeldungen auswerten kann.

Wo man aufpassen muss

YAML-Dateien

Einrückung: immer Leerzeichen, nie Tabs. Unter examples: | beginnt jede Zeile mit genau 4 Leerzeichen und dann - . - story: und - rule: stehen ganz links.
# innerhalb von examples: | ist kein Kommentar, sondern wird als Text mittrainiert.
Annotationen vollständig schreiben: [shower](service), nicht [shower].
Version: In allen Dateien muss version: "3.1" stehen. Bei "3.2" überspringt Rasa die Datei ohne Fehlermeldung.
Dateien ganz ersetzen statt Teile einzufügen. Beim stückweisen Einfügen entstanden bei uns die meisten Fehler.

Konsistenz zwischen den Dateien

Jeder Intent, jede Entity und jede Antwort, die in nlu.yml, stories.yml oder rules.yml vorkommt, muss auch in der domain.yml stehen. Umgekehrt sollte nichts Ungenutztes übrig bleiben.
Die Sentiment-Werte pos, neg und neu müssen in sentiment.py, domain.yml und stories.yml exakt gleich geschrieben sein.
Trainingssätze dürfen sich zwischen Intents nicht überschneiden. Bei uns hätte mood_user mit „great“ und „not good“ mit feedback kollidiert.
{service} in Antworten führt zu „None“, wenn kein Service genannt wird.

Ablauf im Terminal

Nach jedem Neustart des Codespaces zuerst source /workspaces/rasabot/.venv/bin/activate und export NLTK_DATA="$HOME/nltk_data". Vorne muss (rasabot) stehen, sonst landen Pakete im falschen Python.
Nach jeder Änderung neu trainieren mit rasa train. Das gilt für alle Projektdateien und auch für sentiment.py und USE_COMPOUND. Sonst läuft das alte Modell weiter.
Vor dem Training rasa data validate ausführen, das findet die meisten Fehler sofort.
Beim Start auf ERROR ... Could not load model achten. Rasa server is up and running erscheint auch dann, wenn kein Modell geladen wurde.
Im laufenden Server-Terminal keine weiteren Befehle eingeben. Für git und Ähnliches ein zweites Terminal öffnen.
Port 8080 auf Public stellen. Die Widget-URL beginnt mit https:// und endet ohne /.