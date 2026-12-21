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
