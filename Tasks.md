## Add your solutions to the tasks, screenshots and observations in this file.

domain.yml: Ich habe die Entity und den Slot service ergänzt und die Antworten auf das Hotel-Beispiel umgestellt: utter_greet und utter_ask_feedback, dazu utter_thank_you_feedback mit je einer Version für pos, neg und neu. Entfernt habe ich die Mood-Teile, also mood_user, affirm/deny und die alten Antworten.
data/nlu.yml: Es gibt neue Beispielsätze für greet. Unter feedback stehen jetzt viele positive, negative und neutrale Sätze, bei denen der Service markiert ist ([...](service)). Die Mood-Intents sind entfernt.
data/stories.yml: Deine Stories sind umgebaut: mood_user heißt jetzt feedback, die Antwort utter_thank_you_feedback. Jede Story endet mit utter_goodbye, und slot_was_set steht überall. Es gibt jetzt zusätzliche Varianten mit Service, insgesamt 9 Stories.
data/rules.yml: Hier stehen nur noch die Rules für goodbye und bot_challenge.

Nicht geändert haben wir config.yml, components/sentiment.py und den Mood-Bot.
