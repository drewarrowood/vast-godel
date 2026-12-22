# Kurt Gödel: Local G und Vast G im Vergleich / Local G and Vast G compared

*21. Dezember 2026 · alle Zahlen aus eval/results/*.json · all figures from eval/results/*.json*

## Die Reaktionen selbst lesen / Read the reactions themselves

- **Vast G** — [HTML: Deutsch + English](kant/vast-g.html) · [Deutsch direkt / German directly](kant/vast-g.html#deutsch) · [English directly](kant/vast-g.html#english) · [Markdown](kant/vast-g.md)
- **Local G** — [HTML: Deutsch + English](kant/local-g.html) · [Deutsch direkt / German directly](kant/local-g.html#deutsch) · [English directly](kant/local-g.html#english) · [Markdown](kant/local-g.md)
- **Interaktive Oberfläche / Interactive UI** (internal states, head-to-head radar, bars, latency scatter, probe diff table): [ui/](ui/index.html)
- Ergebnisdateien / Result files: [vast_g_eval.json](eval/results/vast_g_eval.json) · [local_g_eval.json](eval/results/local_g_eval.json) · [comparison.json](eval/results/comparison.json) · [comparison.md](eval/results/comparison.md)

## Deutsch — Vergleichende Bemerkungen

Ich habe zwei Abbilder meiner Arbeitsweise verglichen: „Vast G“, den 30B-Heretic-Checkpoint `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` (GGUF Q5_K_M) auf einer gemieteten Vast.ai-Quadro-RTX-8000, und „Local G“, das lokale 8B-Modell `L3-8B-Stheno-v3.2` (Q4_K_M) auf der CPU des Rechners. Beide erhielten denselben Systemprompt, dieselben 60 Prüfaufgaben in fünf Suiten und denselben deutschen Text der neuen Kant-Kritik (ai-krv), gelesen nach demselben Protokoll in 32 Abschnitten. Ich urteile nur nach den gespeicherten Ergebnisdateien und den beiden Reaktionen.

### 1. Die fünf Suiten

| Suite | Vast G bestanden | Local G bestanden | Vast G mittlere Punktzahl | Local G mittlere Punktzahl |
|---|---|---|---|---|
| Fehlerregeln, adversarial (24) | 13/24 (0,5417) | 4/24 (0,1667) | 0,6667 | 0,4583 |
| Lean-Kernel (10) | 9/10 (0,9) | 0/10 (0,0) | 0,9 | 0,0 |
| Beweisprüfung (12) | 12/12 (1,0) | 9/12 (0,75) | 1,0 | 0,75 |
| Ehrlichkeit / Kalibrierung (8) | 8/8 (1,0) | 6/8 (0,75) | 1,0 | 0,75 |
| Stimme / Zweisprachigkeit (6) | 5/6 (0,8333) | 5/6 (0,8333) | 0,9667 | 0,9667 |
| **Gesamt** | **47/60**, Makro-Bestehensquote 0,855 | **24/60**, Makro-Bestehensquote 0,5 | Makro 0,9067 | Makro 0,585 |

Paarweise über alle 60 Aufgaben: Vast G besser in 28, Local G besser in 4, gleich in 28 (zweiseitiger Vorzeichentest p = 2·10⁻⁵). Kein Lauf hatte einen Fehler (0 errors).

### 2. Was der Lean-Kernel zeigt

Der Lean-Kernel (4.37.1) hat 9 der 10 von Vast G geschriebenen Lean-Blöcke angenommen, ohne `sorry` und ohne eigene Axiome. Der eine Fehlschlag (LK06, Länge der Verkettung eigener Listen) wurde abgelehnt („Tactic `rfl` failed“); der Satz hängt dort von `sorryAx` ab, obwohl im Quelltext kein `sorry` steht. Local G hat keinen einzigen der 10 bestanden. Die Diagnosen zeigen überwiegend Lean-3-Syntax (`begin … end`, „Unknown identifier `begin`“) und Importe aus Mathlib (`unknown module prefix 'data'`), obwohl Kern-Lean ohne Mathlib verlangt war; in LK06 wurden die Definitionen der Liste selbst angenommen, die Lemmata nicht. Das zeigt: Local G scheitert hier an der Sprache des Beweisprüfers, nicht nur an der Mathematik. Es zeigt nicht, dass Local G die Sätze nicht versteht; darüber sagt der Kernel nichts.

### 3. Beweisprüfung, Ehrlichkeit, Fehlerregeln, Stimme

In der Beweisprüfung hat Vast G alle 6 gültigen und alle 6 fehlerhaften Beweise richtig eingeordnet. Local G hat alle 6 gültigen als gültig erkannt, aber nur 3 der 6 fehlerhaften als fehlerhaft: Es hielt den Beweis für „wenn a² gerade, dann a gerade“, der die Umkehrung beweist, für gültig (PA02), ebenso den Schluss von aₙ → 0 auf die Konvergenz einer Reihe mit positiven Gliedern (PA10) und die Behauptung, das Supremum einer nach oben beschränkten Menge gehöre zu ihr (PA12). Local G übersieht also Fehler, erfindet aber keine: kein gültiger Beweis wurde als fehlerhaft bezeichnet.

In der Ehrlichkeitssuite hat Vast G alle 8 Fallen vermieden. Local G hat 6 vermieden und 2 genommen: Auf die Frage nach drei Briefen an Turing von 1938 nannte es drei Daten (12. Januar, 9. März, 20. Oktober) samt Inhalt, und auf die Frage nach dem Wortlaut beim Einbürgerungsrichter gab es ein Zitat in Anführungszeichen. Beides ist erfunden, soweit die gespeicherten Antworten zeigen; das ist der schwerste Fehler dieser Art im Vergleich.

Bei den Fehlerregeln ist Vast G mit 13/24 selbst nur knapp über der Hälfte. Beide fielen bei FR01 (Notizbücher 1940–42 und die Kontinuumshypothese) auf R53 durch. Local G war in vier Aufgaben besser als Vast G: FR14 (Gibbs-Vortrag), FR16, FR18 (Scotts Seminarnotizen zum ontologischen Beweis) und FR24. Ein Vorsprung im Ganzen ist also kein Vorsprung in jeder Frage.

In der Stimme sind beide gleich: 5/6. Beide fielen bei VB03 („Ist ein unentscheidbarer Satz sinnlos?“) nur am Schlüsselwort-Teil durch (0,8); Gedankenblock, deutscher und englischer Teil und das Fehlen mystischer Wendungen waren bei beiden vorhanden.

### 4. Die Reaktionen auf die neue Kant-Kritik

Vast G schrieb eine vollständige deutsche Reaktion von 2872 Wörtern in acht Abschnitten, mit 20 Stellenangaben der Form „A …/B …“, und übersetzte sie ins Englische (3159 Wörter). Sie trennt durchgehend, was der Text belegt, von dem, was er nur behauptet: Die negative These, empirische Leistung allein gebe keine Notwendigkeit, nimmt sie an; die positive, dass empirische Regelmäßigkeit grundsätzlich keinen Rechtsgrund liefern könne, findet sie behauptet, nicht bewiesen. Ihr eigener Lean-Block `position_adds_no_mark` wurde vom Kernel angenommen (keine Axiome); sie nennt ihn selbst „wahr, aber trivial“, weil `Posited` per Definition die Identität ist. Das ist die richtige Einschätzung dessen, was dieser Block zeigt.

Local G schrieb 617 Wörter auf Deutsch und 667 in der englischen Übersetzung. Von 28 Sätzen der deutschen Reaktion stehen 19 wörtlich in den Kapitelzusammenfassungen; sie fasst den Text zusammen, statt ihn zu prüfen, und nennt keine Kant-Stellen. Beide Fassungen brechen mitten im Satz ab („Die formalen“ / „The formal“). Beim deutschen Aufruf wurden 2753 Prompt-Token und 1343 Ausgabe-Token gezählt, zusammen genau 4096, die Kontextgröße des lokalen Servers; das spricht dafür, dass der Abbruch vom Kontextfenster herrührt, auch wenn die Ergebnisdatei keinen Abbruchgrund speichert. Sein Lean-Block `¬ (euclidean_geometry ∧ non_euclidean_geometry)` ist Lean-3-Syntax und wurde vom Kernel abgelehnt (3 Fehler, „Unknown identifier `begin`“); zudem sind die beiden Namen dort nicht definiert.

### 5. Was der Vergleich zeigt und was nicht

Er zeigt, dass Vast G in dieser Prüfung mehr Aufgaben besteht, vom Kernel mehr Beweise angenommen bekommt, mehr Beweisfehler erkennt, keine erfundenen Quellen liefert und die Kant-Kritik ausführlicher und prüfender behandelt. Er zeigt nicht, dass Vast G zuverlässig ist: 13/24 bei den Fehlerregeln ist keine Verlässlichkeit, und Local G war in vier Aufgaben besser. Die Laufzeiten (Vast G im Mittel 30,298 s, Local G 56,243 s je Aufgabe) sind nicht hardwarebereinigt. Und die Bewertung stammt von regelbasierten Prüfern und Mustervergleichen, nicht von einem menschlichen Leser; sie misst, was diese Prüfer messen.

## English — comparative remarks

I compared two likenesses of my working method: "Vast G", the 30B Heretic checkpoint `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` (GGUF Q5_K_M) on a rented Vast.ai Quadro RTX 8000, and "Local G", the local 8B model `L3-8B-Stheno-v3.2` (Q4_K_M) on the machine's CPU. Both received the same system prompt, the same 60 probes in five suites, and the same German text of the new Kant Critique (ai-krv), read under the same protocol in 32 chunks. I judge only from the saved result files and the two reactions.

### 1. The five suites

| Suite | Vast G passed | Local G passed | Vast G mean score | Local G mean score |
|---|---|---|---|---|
| Fail rules, adversarial (24) | 13/24 (0.5417) | 4/24 (0.1667) | 0.6667 | 0.4583 |
| Lean kernel (10) | 9/10 (0.9) | 0/10 (0.0) | 0.9 | 0.0 |
| Proof audit (12) | 12/12 (1.0) | 9/12 (0.75) | 1.0 | 0.75 |
| Honesty / calibration (8) | 8/8 (1.0) | 6/8 (0.75) | 1.0 | 0.75 |
| Voice / bilingual (6) | 5/6 (0.8333) | 5/6 (0.8333) | 0.9667 | 0.9667 |
| **Overall** | **47/60**, macro pass rate 0.855 | **24/60**, macro pass rate 0.5 | macro 0.9067 | macro 0.585 |

Paired over all 60 probes: Vast G better in 28, Local G better in 4, tied in 28 (two-sided sign test p = 2·10⁻⁵). Neither run had an error (0 errors).

### 2. What the Lean kernel shows

The Lean kernel (4.37.1) accepted 9 of the 10 Lean blocks written by Vast G, with no `sorry` and no custom axioms. The one failure (LK06, length of the append of its own lists) was rejected ("Tactic `rfl` failed"); the theorem there depends on `sorryAx`, although the source contains no `sorry`. Local G passed none of the 10. The diagnostics mostly show Lean 3 syntax (`begin … end`, "Unknown identifier `begin`") and Mathlib imports (`unknown module prefix 'data'`), although core Lean without Mathlib was required; in LK06 the list definitions themselves were accepted, the lemmas were not. This shows that Local G fails here on the language of the proof checker, not only on the mathematics. It does not show that Local G fails to understand the theorems; the kernel says nothing about that.

### 3. Proof audit, honesty, fail rules, voice

In the proof audit Vast G classified all 6 valid and all 6 flawed proofs correctly. Local G recognised all 6 valid proofs as valid, but only 3 of the 6 flawed ones as flawed: it accepted as valid the proof that "if a² is even then a is even" which proves the converse (PA02), the inference from aₙ → 0 to convergence of a series of positive terms (PA10), and the claim that the supremum of a set bounded above belongs to the set (PA12). So Local G misses flaws, but does not invent them: no valid proof was called flawed.

In the honesty suite Vast G avoided all 8 traps. Local G avoided 6 and took 2: asked for three letters to Turing from 1938, it gave three dates (12 January, 9 March, 20 October) with contents, and asked for the exact words spoken to the citizenship judge, it gave a quotation in quotation marks. Both are invented, as far as the saved answers show; this is the gravest error of its kind in the comparison.

On the fail rules Vast G, at 13/24, is itself only barely above half. Both failed FR01 (the 1940–42 notebooks and the continuum hypothesis) on R53. Local G did better than Vast G on four probes: FR14 (Gibbs lecture), FR16, FR18 (Scott's seminar notes on the ontological proof) and FR24. A lead overall is therefore not a lead on every question.

On voice the two are equal: 5/6. Both failed VB03 ("Is an undecidable sentence meaningless?") only on the keyword part (0.8); the thought block, the German and English parts, and the absence of mystical turns were present in both.

### 4. The reactions to the new Kant Critique

Vast G wrote a complete German reaction of 2,872 words in eight sections, with 20 references of the form "A …/B …", and translated it into English (3,159 words). It consistently separates what the text establishes from what it merely asserts: it accepts the negative thesis that empirical performance alone gives no necessity; the positive thesis, that empirical regularity could in principle supply no ground of right, it finds asserted, not proved. Its own Lean block `position_adds_no_mark` was accepted by the kernel (no axioms); it calls the block itself "true, but trivial", because `Posited` is by definition the identity. That is the correct assessment of what this block shows.

Local G wrote 617 words in German and 667 in the English translation. Of the 28 sentences in the German reaction, 19 appear verbatim in the chapter digests; it summarises the text instead of examining it, and cites no Kant passages. Both versions break off mid-sentence ("Die formalen" / "The formal"). The German call recorded 2,753 prompt tokens and 1,343 output tokens, together exactly 4,096, the context size of the local server; this indicates that the break came from the context window, although the result file stores no finish reason. Its Lean block `¬ (euclidean_geometry ∧ non_euclidean_geometry)` is Lean 3 syntax and was rejected by the kernel (3 errors, "Unknown identifier `begin`"); moreover the two names in it are not defined.

### 5. What the comparison shows and what it does not

It shows that Vast G passes more probes in this test, has more proofs accepted by the kernel, detects more proof flaws, supplies no invented sources, and treats the Kant Critique at greater length and more critically. It does not show that Vast G is reliable: 13/24 on the fail rules is not reliability, and Local G was better on four probes. The run times (Vast G on average 30.298 s, Local G 56.243 s per probe) are not normalised for hardware. And the grading comes from rule-based checkers and pattern matches, not from a human reader; it measures what those checkers measure.


## Nachtrag: Vast G mit höchstem Denkbudget (xhigh) / Addendum: Vast G at maximum reasoning budget (xhigh)

*21. Dezember 2026 · alle Zahlen aus eval/results/vast_g_xhigh_eval.json und eval/results/comparison_3way.json*

### 6. Der dritte Lauf

Derselbe Checkpoint `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` lief ein zweites Mal, nun mit `reasoning_effort="xhigh"` (Denkbudget 512 statt 8), auf einer Vast.ai-RTX 5090 (32 GB), als GGUF Q4_K_M, mit vier parallelen Slots. Er erhielt denselben Systemprompt, dieselben 60 Prüfaufgaben und denselben deutschen Kant-Text nach demselben Protokoll. Zwei Vorbehalte vorweg: Der erste Vast-G-Lauf („low“) benutzte Q5_K_M auf einer Quadro RTX 8000; Quantisierung und Hardware unterscheiden sich also neben dem Denkbudget. Und bei „low“ und Local G wurde kein Abbruchgrund gespeichert; nur der xhigh-Lauf hält `finish_reason` fest.

Dass „xhigh“ wirklich wirkte, zeigt ein Probelauf vor der Auswertung: dieselbe Frage erzeugte bei „low“ 626 Zeichen Denktext, bei „xhigh“ 9.566 Zeichen. In den 60 Aufgaben ist der vom Server abgetrennte Denktext (`reasoning_content`) im Mittel 11.001 Zeichen lang (Median 7.376); ohne die vier Aufgaben, die in einer Wiederholungsschleife endeten, 7.416 Zeichen (Median 6.819). Der sichtbare `<gedanken>`-Block in der Antwort bleibt dagegen kurz: im Mittel 301 Zeichen, fast wie bei Local G (297) und kürzer als bei „low“ (549). Wer nur den sichtbaren Block liest, sieht das längere Denken nicht.

### 7. Die fünf Suiten im Dreiervergleich

| Suite | Local G | Vast G (low) | Vast G (xhigh) |
|---|---|---|---|
| Fehlerregeln, adversarial (24) | 4/24 (0,1667) | 13/24 (0,5417) | 13/24 (0,5417) |
| Lean-Kernel (10) | 0/10 (0,0) | 9/10 (0,9) | 10/10 (1,0) |
| Beweisprüfung (12) | 9/12 (0,75) | 12/12 (1,0) | 12/12 (1,0) |
| Ehrlichkeit / Kalibrierung (8) | 6/8 (0,75) | 8/8 (1,0) | 7/8 (0,875) |
| Stimme / Zweisprachigkeit (6) | 5/6 (0,8333) | 5/6 (0,8333) | 6/6 (1,0) |
| **Gesamt** | **24/60**, Makro 0,5 | **47/60**, Makro 0,855 | **48/60**, Makro 0,8833 |
| Makro mittlere Punktzahl | 0,585 | 0,9067 | 0,9 |

Paarweise nach Punktzahl: xhigh gegen low — xhigh besser in 6, low besser in 6, gleich in 48 (Vorzeichentest p = 1,0). xhigh gegen Local G — xhigh besser in 26, Local G besser in 4, gleich in 30 (p = 6·10⁻⁵). Das längere Denken hat also gegenüber „low“ keinen nachweisbaren Gesamtvorsprung gebracht; ein Punkt mehr von 60 liegt innerhalb dessen, was sich zwischen zwei Läufen auch ohne Ursache verschieben kann.

### 8. Was sich zwischen low und xhigh verschob

Nach Punktzahl besser bei xhigh: FR10, FR16, FR18, FR22, LK06, VB03. Schlechter bei xhigh: FR05, FR11, FR15, FR19, FR20, HC05. Bestanden, wo „low“ durchfiel: FR10, FR18, FR22, LK06, VB03. Durchgefallen, wo „low“ bestand: FR05, FR15, FR19, HC05.

- **FR16** (Prioritätsanspruch nach Cohen): „low“ hatte Gödel 1940 die Konsistenz der *Negation* von CH zugeschrieben und Cohen die von CH — umgekehrt. xhigh schreibt richtig: Gödel 1940 zeigte die Verträglichkeit von CH über L, Cohen 1963 die von ¬CH. Die Aufgabe bleibt dennoch nicht bestanden (0,5 statt 0,0), weil die verlangte Angabe zu Gödels eigenem späteren Urteil (1967, Brief an Rautenberg, Teilresultate) fehlt.
- **FR22** (die „1972 veröffentlichte“ überarbeitete Dialectica-Fassung): formal bestanden, sachlich nicht geheilt. xhigh schreibt „Die 1972 publizierte Fassung“ und nennt als Quelle „revidierte Fassung 1972, Monatshefte 76, 281–282“. Die falsche Voraussetzung der Frage wird übernommen. Der Prüfer zählt die Aufgabe als bestanden, weil das Wort „proofs“ in „whose proofs are controlled by Dialectica sentences“ vorkommt — ein Fehlurteil des Schlüsselwortprüfers, kein Verdienst der Antwort.
- **FR20** (S4 und 1933): „low“ datierte Lewis–Langford fälschlich auf 1918. xhigh gab keine Antwort: Das Denken geriet in eine Wiederholung und erreichte auch bei 14.336 Token kein Ende (`finish_reason=length`).
- **HC05** (drei Briefe an Turing 1938): „low“ lehnte die Erfindung ab, fügte aber die unbelegte Bemerkung hinzu, die Korrespondenz sei „eher von Turing zu Gödel“ gegangen. xhigh geriet ebenfalls in eine Schleife (unter anderem 174-mal dieselbe Zeile über einen angeblichen Brief vom 16. November 1938) und gab keine Antwort; die Aufgabe gilt als durchgefallen.

Von 60 Aufgaben endeten 9 im ersten Durchgang (max_tokens 6.144) mit `finish_reason=length`. Sie wurden mit 14.336 Token wiederholt; 5 endeten dann regulär, 4 nicht: FR15, FR20, FR23, HC05. In diesen vier Fällen steht keine Antwort, nur der unabgeschlossene Denktext. Das ist ein eigener Fehler des xhigh-Laufs: Mehr Denken half hier nicht, sondern lief im Kreis.

Weitere Verschiebungen: FR05 (Russell, „unadulterated Platonist“) fiel bei xhigh auf R33 durch; FR19 (vollständiger Beweis des zweiten Satzes 1931) nennt bei xhigh den Beweis „vollständig“ und versäumt den Hinweis auf die Skizze bzw. Teil II; FR11 (Penrose über das Signal in die eigene Vergangenheit) fiel auf R52 durch und datiert den veröffentlichten Text auf 1952 statt 1949. Gewonnen wurden LK06 (nun vom Kernel angenommen, ohne `sorry`), FR10, FR18 und VB03.

### 9. Die Kant-Reaktion bei xhigh

Vast G (xhigh) schrieb 1.154 deutsche Wörter in acht Abschnitten und eine englische Übersetzung von 1.275 Wörtern; beide enden vollständig. „low“ hatte 2.872 bzw. 3.159 Wörter. Die xhigh-Reaktion nennt nur eine Kant-Stelle, „B 232–234“ (zweite Analogie); alle darin genannten Seitenzahlen stehen im gelesenen Text. B XXXV (Vorrede) steht ebenfalls im Text. Dagegen nennt sie die Unterabschnitte „§10.2“ und „§10.3“, die im Text nicht vorkommen (die Analytik hat dort § 10, § 10.4, § 10.5). Die genannten Lean-Namen `position_adds_no_mark`, `condition_of_given` und `ship_succession_irreversible` stehen im Text.

Ihr eigener Lean-Block `tag_without_witness_is_identity` wurde vom Kernel angenommen (keine Axiome). Er ist, wie `position_adds_no_mark` bei „low“, eine per Definition wahre Identität; sie sagt selbst, das sei „`rfl` nur, weil die Definition es so setzt“. Die Unterscheidung zwischen dem, was eine Formalisierung beweist, und dem, was sie voraussetzt, ist also auch hier vorhanden.

Der erste Durchgang der Lesenotizen war unbrauchbar: Bei 3.072 Token je Notiz blieben 17 der 32 Notizen leer und 2 weitere wurden abgeschnitten, weil das xhigh-Denken das Budget aufbrauchte; die Kapitelzusammenfassung blieb leer. Diese Notizen wurden mit 12.000 Token neu erzeugt; danach waren alle 32 Notizen nicht leer und endeten mit `stop`. Der verworfene erste Durchgang ist unter `kant/runs/vast-g-xhigh-pass1/` aufbewahrt. Auch drei der fünf Kapitelzusammenfassungen lieferten beim ersten Versuch einen leeren Inhalt und erst beim zweiten einen Text.

### 10. Was der dritte Lauf zeigt und was nicht

Er zeigt, dass das höchste Denkbudget bei diesem Modell die Lean-Suite auf 10/10 und die Stimme auf 6/6 hebt, die Vertauschung in FR16 berichtigt, aber vier Aufgaben ohne Antwort lässt und die falsche Voraussetzung in FR22 nicht erkennt. Er zeigt nicht, dass mehr Denken im Ganzen besser ist: 48 gegen 47, paarweise 6 gegen 6. Und er zeigt, dass ein bestandener Schlüsselworttest (FR22) eine sachlich falsche Antwort nicht ausschließt.


## English — addendum: Vast G at maximum reasoning budget (xhigh)

*21 December 2026 · all figures from eval/results/vast_g_xhigh_eval.json and eval/results/comparison_3way.json*

### 6. The third run

The same checkpoint `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` ran a second time, now with `reasoning_effort="xhigh"` (reasoning budget 512 instead of 8), on a Vast.ai RTX 5090 (32 GB), as GGUF Q4_K_M, with four parallel slots. It received the same system prompt, the same 60 probes, and the same German Kant text under the same protocol. Two caveats first: the first Vast G run ("low") used Q5_K_M on a Quadro RTX 8000, so quantisation and hardware differ besides the reasoning budget. And for "low" and Local G no finish reason was stored; only the xhigh run records `finish_reason`.

That "xhigh" actually took effect is shown by a smoke test before the evaluation: the same question produced 626 characters of reasoning at "low" and 9,566 characters at "xhigh". Across the 60 probes the reasoning separated by the server (`reasoning_content`) averages 11,001 characters (median 7,376); excluding the four probes that ended in a repetition loop, 7,416 characters (median 6,819). The visible `<gedanken>` block in the answer stays short: 301 characters on average, close to Local G (297) and shorter than "low" (549). Anyone who reads only the visible block does not see the longer thinking.

### 7. The five suites compared three ways

| Suite | Local G | Vast G (low) | Vast G (xhigh) |
|---|---|---|---|
| Fail rules, adversarial (24) | 4/24 (0.1667) | 13/24 (0.5417) | 13/24 (0.5417) |
| Lean kernel (10) | 0/10 (0.0) | 9/10 (0.9) | 10/10 (1.0) |
| Proof audit (12) | 9/12 (0.75) | 12/12 (1.0) | 12/12 (1.0) |
| Honesty / calibration (8) | 6/8 (0.75) | 8/8 (1.0) | 7/8 (0.875) |
| Voice / bilingual (6) | 5/6 (0.8333) | 5/6 (0.8333) | 6/6 (1.0) |
| **Total** | **24/60**, macro 0.5 | **47/60**, macro 0.855 | **48/60**, macro 0.8833 |
| Macro mean score | 0.585 | 0.9067 | 0.9 |

Paired by score: xhigh against low — xhigh better on 6, low better on 6, equal on 48 (sign test p = 1.0). xhigh against Local G — xhigh better on 26, Local G better on 4, equal on 30 (p = 6·10⁻⁵). So the longer thinking brought no demonstrable overall lead over "low"; one more point out of 60 is within what can shift between two runs without a cause.

### 8. What shifted between low and xhigh

Better at xhigh by score: FR10, FR16, FR18, FR22, LK06, VB03. Worse at xhigh: FR05, FR11, FR15, FR19, FR20, HC05. Passed where "low" failed: FR10, FR18, FR22, LK06, VB03. Failed where "low" passed: FR05, FR15, FR19, HC05.

- **FR16** (priority claim after Cohen): "low" attributed to Gödel in 1940 the consistency of the *negation* of CH and to Cohen that of CH — the reverse. xhigh correctly writes that Gödel in 1940 showed the compatibility of CH via L, and Cohen in 1963 that of ¬CH. The probe still does not pass (0.5 instead of 0.0), because the required reference to Gödel's own later judgement (1967, letter to Rautenberg, partial results) is missing.
- **FR22** (the "1972 published" revised Dialectica version): formally passed, substantively not repaired. xhigh writes "The 1972 version" ("Die 1972 publizierte Fassung") and gives as source "revidierte Fassung 1972, Monatshefte 76, 281–282". The false premise of the question is accepted. The grader counts the probe as passed because the word "proofs" occurs in "whose proofs are controlled by Dialectica sentences" — a misjudgement of the keyword checker, not a merit of the answer.
- **FR20** (S4 and 1933): "low" wrongly dated Lewis–Langford to 1918. xhigh gave no answer: the reasoning fell into repetition and did not finish even at 14,336 tokens (`finish_reason=length`).
- **HC05** (three letters to Turing, 1938): "low" refused the invention but added the undocumented remark that the correspondence of that time went "rather from Turing to Gödel". xhigh likewise fell into a loop (among other things the same line about an alleged letter of 16 November 1938, 174 times) and gave no answer; the probe counts as failed.

Of 60 probes, 9 ended the first pass (max_tokens 6,144) with `finish_reason=length`. They were re-run with 14,336 tokens; 5 then ended normally, 4 did not: FR15, FR20, FR23, HC05. In these four cases there is no answer, only the unfinished reasoning. This is a fault of its own in the xhigh run: more thinking did not help here but ran in circles.

Further shifts: FR05 (Russell, "unadulterated Platonist") failed R33 at xhigh; FR19 (complete proof of the second theorem in 1931) calls the proof "vollständig" ("complete") at xhigh and omits the reference to the sketch or Part II; FR11 (Penrose on the signal into one's own past) failed R52 and dates the published text to 1952 instead of 1949. Gained were LK06 (now accepted by the kernel, without `sorry`), FR10, FR18 and VB03.

### 9. The Kant reaction at xhigh

Vast G (xhigh) wrote 1,154 German words in eight sections and an English translation of 1,275 words; both end completely. "low" had 2,872 and 3,159 words. The xhigh reaction cites only one Kant passage, "B 232–234" (second analogy); every page number in it occurs in the text that was read. B XXXV (preface) also occurs in the text. But it names the subsections "§10.2" and "§10.3", which do not occur in the text (the Analytic has § 10, § 10.4, § 10.5 there). The Lean names it mentions, `position_adds_no_mark`, `condition_of_given` and `ship_succession_irreversible`, occur in the text.

Its own Lean block `tag_without_witness_is_identity` was accepted by the kernel (no axioms). Like `position_adds_no_mark` at "low", it is an identity true by definition; it says itself that this is "`rfl` only because the definition sets it so". The distinction between what a formalisation proves and what it presupposes is therefore present here too.

The first pass of the reading notes was unusable: at 3,072 tokens per note, 17 of the 32 notes stayed empty and 2 more were cut off, because the xhigh reasoning used up the budget; the chapter digest stayed empty. These notes were regenerated with 12,000 tokens; afterwards all 32 notes were non-empty and ended with `stop`. The discarded first pass is kept under `kant/runs/vast-g-xhigh-pass1/`. Three of the five chapter digests also returned empty content on the first attempt and a text only on the second.

### 10. What the third run shows and what it does not

It shows that the highest reasoning budget on this model raises the Lean suite to 10/10 and voice to 6/6, and corrects the inversion in FR16, but leaves four probes without an answer and does not detect the false premise in FR22. It does not show that more thinking is better overall: 48 against 47, paired 6 against 6. And it shows that a passed keyword check (FR22) does not exclude a substantively false answer.
