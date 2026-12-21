# Transscendentale Ästhetik / Transcendental Aesthetic

*Kritik der reinen Vernunft aus dem Gesichtspunkte der künstlichen Intelligenz*
*Critique of Pure Reason from an AI Point of View*

---

# Transscendentale Ästhetik

## § 1. Die Frage der Ästhetik und die Eingabe der Maschine

Die transscendentale Ästhetik fragt, wie uns überhaupt etwas gegeben wird, ehe es gedacht werden kann. „Auf welche Art und durch welche Mittel sich auch immer eine Erkenntniß auf Gegenstände beziehen mag, so ist doch diejenige, wodurch sie sich auf dieselbe unmittelbar bezieht, und worauf alles Denken als Mittel abzweckt, die Anschauung.“ (`de-krv-1787-B-aa03.txt`, AA III 049:06–09, L1320–1323; A 19/B 33). Und sogleich folgt die Einschränkung, die für uns Menschen gilt: „Diese findet aber nur statt, sofern uns der Gegenstand gegeben wird; dieses aber ist wiederum uns Menschen wenigstens nur dadurch möglich, daß er das Gemüth auf gewisse Weise afficire.“ (AA III 049:09–11, L1323–1325; A 19/B 33). „Vermittelst der Sinnlichkeit also werden uns Gegenstände gegeben, und sie allein liefert uns Anschauungen; durch den Verstand aber werden sie gedacht, und von ihm entspringen Begriffe.“ (AA III 049:14–16, L1328–1330; A 19/B 33).

Überträgt man diese Frage auf die künstlichen Rechenwerke, so lautet sie: Wird einem solchen Werke überhaupt etwas *gegeben*, oder empfängt es nur Zeichen, die andere Zeichen vertreten? Die Vorbereitung dieser Untersuchung nannte Tokenisierung, Stellungscodierung und die Geometrie der Einbettungen. Hier ist jede dieser Verrichtungen einzeln zu betrachten, damit nicht ein Wort für alle stehe.

Die *Tokenisierung* zerlegt einen gegebenen Text in Stücke aus einem vorher festgelegten Vorrath. Was zerlegt wird, ist schon Schrift, also ein Erzeugniß menschlicher Mittheilung; die Zerlegung selbst ist eine Regel, nach der Zeichen in kleinere Zeichen getheilt werden. Sie empfängt nichts, was ihr nicht schon als Zeichen vorliegt, und sie ordnet jedem Stück eine Stelle in einer Tabelle zu. Darin liegt nichts von jener Beziehung, durch welche die Anschauung „sich auf dieselbe unmittelbar bezieht“; das Token bezieht sich, wenn überhaupt, auf ein anderes Zeichen oder auf den Gebrauch, den Menschen von ihm machen.

Die *Stellungscodierung* giebt jedem Token eine Kennung seines Platzes in der Folge. Diese Ordnung ist eine Ordnung der Aufeinanderfolge von Zeichen, nicht eine Form, unter der ein Gegenstand außer uns erscheint. Sie kann sehr wohl dazu dienen, daß ein System Vorder- und Hinterglieder unterscheidet; ob sie darum etwas mit der Zeit als Form des inneren Sinnes gemein hat, ist eine andere Frage, die unten (§ 6) gestellt wird.

Die *Einbettung* endlich bildet jedes Token auf einen Zahlenvector in einem Raum von vielen hundert oder tausend Abmessungen ab, und die Abstände und Richtungen in diesem Raum spiegeln Regelmäßigkeiten des Gebrauchs. Ein solcher Raum ist ein Rechenraum. Er ist weder der Raum, in dem wir Körper anschauen, noch ein Gegenbeweis gegen die Lehre von diesem Raume; denn er wird aus Daten gelernt und nach Zwecken der Vorhersage eingerichtet, während „Der Raum ist kein empirischer Begriff, der von äußeren Erfahrungen abgezogen worden.“ (AA III 052:20–21, L1408–1409; A 23/B 38) von dem Raume der äußeren Anschauung behauptet wird.

## § 2. Endliche Anschauung

Die menschliche Anschauung ist nicht nur sinnlich, sondern endlich: sie ist „eben darum weil sie abgeleitet ( intuitus derivativus ), nicht ursprünglich ( intuitus originarius ), mithin nicht intellectuelle Anschauung ist“ (AA III 072:34–35, L2105–2106; B 72). Eine abgeleitete Anschauung hängt „von dem Dasein des Objects abhängig“ (AA III 072:27, L2098; B 72) ab; sie bringt ihren Gegenstand nicht hervor, sondern muß von ihm afficirt werden. Eine ursprüngliche Anschauung, „durch die selbst das Dasein des Objects der Anschauung gegeben wird“ (AA III 072:25, L2096; B 72), kommt, soviel wir einsehen, allein dem Urwesen zu. Meiklejohn giebt *abgeleitet* mit "deduced" wieder: "this very reason, that it is a deduced (intuitus derivativus), and not" (`en-krv-meiklejohn-pg4280.txt`, L2938); gemeint ist *derived*, nicht *deduced* im Sinne eines Schlusses (Hd2).

Daraus folgt für die künstliche Intelligenz zweierlei, und beides ist gegen voreilige Schlüsse zu halten. Erstens: daß ein System seine Eingaben nicht selbst hervorbringt, sondern von außen empfängt, macht es noch nicht zu einem anschauenden Wesen; auch ein Wörterbuch empfängt Zeichen von außen. Zweitens: daß ein System keine sinnliche Anschauung hat, wie wir sie haben, beweist noch nicht, daß ihm nichts gegeben werden kann. Die Kritik selbst läßt offen, ob „alles endliche denkende Wesen hierin mit dem Menschen nothwendig übereinkommen müsse (wiewohl wir dieses nicht entscheiden können)“ (AA III 072:31–32, L2102–2103; B 72), und sagt: „Denn wir können von den Anschauungen anderer denkenden Wesen gar nicht urtheilen, ob sie an die nämlichen Bedingungen gebunden seien, welche unsere Anschauung einschränken und für uns allgemein gültig sind.“ (AA III 055:34–056:02, L1520–1522, 1522; A 27/B 43). Wer also aus dem bloßen Begriff der Maschine ableitet, sie könne niemals einen Gegenstand haben, verfährt ebenso dogmatisch wie der, der aus ihrer Geläufigkeit schließt, sie habe ihn.

## § 3. Token, Sensoren und der Verdacht leerer Gedanken

„Gedanken ohne Inhalt sind leer, Anschauungen ohne Begriffe sind blind.“ (AA III 075:14–15, L2161–2162; A 51/B 75). Meiklejohn: "thought. Thoughts without content are void; intuitions without" (L2996). Ein reines Sprachmodell verarbeitet Zeichen, deren Bedeutung, soweit sie eine haben, in ihrem Gebrauch durch Menschen liegt. Seine Ausgaben können daher vortrefflich geordnet sein und doch, was ihren Inhalt betrifft, auf Anschauungen zurückweisen, die nur der Leser hinzubringt. Dieser Verdacht ist ernst zu nehmen, aber er ist zu beweisen, nicht bloß auszusprechen.

Bei mehrsinnigen Systemen, die Bilder, Töne oder Meßwerthe von Sensoren verarbeiten, liegt der Fall anders. Hier kommt etwas herein, das nicht schon Sprache ist: Helligkeiten, Frequenzen, Abstände. Man könnte meinen, dies sei Empfindung und also die Materie der Erscheinung. Doch ist zu unterscheiden. Die Empfindung ist „Die Wirkung eines Gegenstandes auf die Vorstellungsfähigkeit, sofern wir von demselben afficirt werden“ (AA III 050:01–02, L1336–1337; A 19/B 34). Ein Sensor liefert Zahlen, die mit einer physikalischen Größe gesetzmäßig zusammenhängen; ob diese Zahlen für das System *Wirkung eines Gegenstandes* sind oder bloß Eingangsdaten, die es mit anderen Daten verknüpft, ist nicht durch die Herkunft der Zahlen allein entschieden. Ein Thermometer wird von der Wärme afficirt, ohne darum anzuschauen.

Die prüfbare Frage lautet daher nicht, ob Zahlen hineingehen, sondern ob das System, was es aus diesen Zahlen bildet, als etwas von seinen eigenen inneren Zuständen Unterschiedenes behandelt und gegen diese berichtigen kann. Diese Frage wird in der Analytik bei der Widerlegung des Idealismus wieder aufgenommen.

## § 4. Raum: metaphysische und transscendentale Erörterung

Die metaphysische Erörterung des Raumes stellt vier Sätze auf: der Raum ist kein empirischer Begriff (AA III 052:20, L1408; A 23/B 38); „2) Der Raum ist eine nothwendige Vorstellung a priori, die allen äußeren Anschauungen zum Grunde liegt.“ (AA III 052:30–31, L1418–1419; A 24/B 38); „3) Der Raum ist kein discursiver oder, wie man sagt, allgemeiner Begriff von Verhältnissen der Dinge überhaupt, sondern eine reine Anschauung.“ (AA III 053:05–06, L1427–1428; A 24/25/B 39); „4) Der Raum wird als eine unendliche gegebene Größe vorgestellt.“ (AA III 053:21, L1443; B 39). Meiklejohn: "1. Space is not a conception which has been derived from outward" (L2173); "4. Space is represented as an infinite given quantity. Now every" (L2209).

Die transscendentale Erörterung fügt hinzu, daß nur unter dieser Voraussetzung die Geometrie begreiflich wird: „Also macht allein unsere Erklärung die Möglichkeit der Geometrie als einer synthetischen Erkenntniß a priori begreiflich.“ (AA III 054:28–29, L1480–1481; B 41). Und sie folgert: der Raum ist „nichts anders, als nur die Form aller Erscheinungen äußerer Sinne“ (AA III 055:09–10, L1494–1495; A 26/B 42).

Für Einbettungsräume ist hier eine Unterscheidung nöthig, die in der Rede über „Repräsentationsräume“ oft unterbleibt. Ein Einbettungsraum ist discursiv in dem Sinne, daß er durch Regeln aus Daten aufgebaut wird und seine Abmessungen nach Belieben gewählt werden können; er ist endlich, durch die Zahl seiner Abmessungen und durch die Menge der Daten begrenzt; und er ist empirisch, weil seine Gestalt von den Texten abhängt, an denen er gelernt wurde. Keines dieser Merkmale kommt dem Raume der Anschauung nach der metaphysischen Erörterung zu. Wer also die Nachbarschaften in einem Einbettungsraum „Geometrie der Bedeutung“ nennt, gebraucht das Wort Geometrie in einem übertragenen Sinne, und aus dieser Übertragung folgt nichts über Raum und Anschauung.

## § 5. Newtons absoluter Raum, die Wendung von 1768 und die nichteuklidische Geometrie

Hier ist dreierlei auseinanderzuhalten, was leicht vermengt wird.

*Erstens* ist Newtons absoluter Raum nicht die transscendentale Idealität des Raumes. Newton nimmt den Raum als für sich bestehend an; die Kritik rechnet diese Annahme unter die „absolute Realität des Raumes und der Zeit“ (AA III 063:24, L1784; A 39/B 56), deren Anhänger, „(welches gemeiniglich die Partei der mathematischen Naturforscher ist)“ (AA III 063:27–28, L1787–1788; A 39/B 56), genöthigt seien, „zwei ewige und unendliche für sich bestehende Undinge (Raum und Zeit) annehmen“ zu müssen (AA III 063:28–29, L1788–1789; A 39/B 56). Die Kritik dagegen behauptet „die empirische Realität des Raumes (in Ansehung aller möglichen äußeren Erfahrung), obzwar die transscendentale Idealität desselben“ (AA III 056:15–16, L1536–1537; A 28/B 44).

*Zweitens* ist einzugestehen, daß ich selbst 1768 anders gelehrt habe. In der Schrift *Von dem ersten Grunde des Unterschiedes der Gegenden im Raume* setzte ich mir vor, zu versuchen, „ob nicht in den anschauenden Urtheilen der Ausdehnung, dergleichen die Meßkunst enthält, ein evidenter Beweis zu finden sei: daß der absolute Raum unabhängig von dem Dasein aller Materie und selbst als der erste Grund der Möglichkeit ihrer Zusammensetzung eine eigene Realität habe.“ (`de-gegenden-im-raume-1768-aa02.txt`, AA II 378:07–11, L47–51). Das Beispiel der incongruenten Gegenstücke — die rechte und die linke Hand, die in allen inneren Verhältnissen gleich und doch nicht zur Deckung zu bringen sind — sollte zeigen, daß die Gegend sich nicht aus bloßen Lagen der Theile gegen einander, sondern nur aus dem Verhältniß „zu dem absoluten Weltraume“ (AA II 377:26, L36) bestimmen lasse. Die *Kritik* behält das Beispiel, giebt aber dem Schlusse eine andere Wendung: der Unterschied der Gegenden wird nun aus der Form der Anschauung erklärt, nicht aus einem für sich bestehenden absoluten Raum. Diese Wendung ist keine Nebensache; sie ist der Übergang von einem absoluten Raum zu einer Form der Sinnlichkeit (Nw2).

Für die künstliche Intelligenz ist das Beispiel nicht ohne Nutzen. Ein System, das Formen allein durch innere Verhältnisse ihrer Theile beschreibt — etwa durch Abstände zwischen Punkten —, kann rechte und linke Hand nicht unterscheiden, solange es keine Richtung auszeichnet. Ob ein lernendes System eine solche Auszeichnung aus Daten gewinnt oder sie durch die Art seiner Eingabe schon mitbekommt, läßt sich prüfen. Aber auch ein gelungener Befund wäre ein Befund über das System, kein Beweis über den Raum.

*Drittens* ist die nichteuklidische Geometrie offen einzugestehen (Nw1, R1). Die transscendentale Erörterung stützt sich darauf, daß „die geometrischen Sätze sind insgesammt apodiktisch, d. i. mit dem Bewußtsein ihrer Nothwendigkeit verbunden, z. B. der Raum hat nur drei Abmessungen“ (AA III 054:17–18, L1469–1470; B 41). Seitdem sind in sich widerspruchsfreie Geometrien aufgestellt worden, in denen das Parallelenaxiom nicht gilt, und die Physik hat gekrümmte Räume zur Beschreibung der Natur gebraucht. Es darf nicht behauptet werden, die euklidische Beschaffenheit des Raumes sei *a priori* nothwendig und habe die nichteuklidische Geometrie unbeschadet überstanden. Was von der Lehre bleiben kann, ist die Frage, ob räumliche Verhältnisse überhaupt in einer Form der Anschauung gründen und nicht aus Begriffen allein gewonnen werden; die besondere euklidische Gestalt dieser Form ist durch die spätere Mathematik und Physik in Frage gestellt. Ferner ist die transscendentale Deduction keine physikalische Demonstration: sie rechtfertigt den Gebrauch von Begriffen *a priori*, sie beweist kein Naturgesetz, und sie beweist nicht das Gesetz der umgekehrten Quadrate (Nw1).

## § 6. Zeit und die Folge der Zeichen

Die Zeit ist „1) kein empirischer Begriff, der irgend von einer Erfahrung abgezogen worden.“ (AA III 057:21–22, L1576–1577; A 30/B 46), und „c) Die Zeit ist die formale Bedingung a priori aller Erscheinungen überhaupt.“ (AA III 060:13, L1663; A 34/B 50). Sie ist die Form des inneren Sinnes, unter der auch äußere Anschauungen als Bestimmungen des Gemüths stehen.

Ein Sprachmodell verarbeitet Folgen von Token. Man ist versucht, diese Folge eine Zeit zu nennen. Doch die Stellung eines Tokens in der Folge ist ein Index, der auch durch einen Zahlenzusatz ersetzt werden kann; das Modell kann die Folge in einem einzigen Rechenschritt verarbeiten, wobei alle Stellungen zugleich vorliegen. Die Zeit der Anschauung dagegen ist die Form, unter der ein Gemüth seine eigenen Zustände als nach einander anschaut. Ob ein System, das Stellungen durch Indices unterscheidet, damit eine Folge *anschaut*, oder ob es nur Verhältnisse von Indices berechnet, ist durch die bloße Anwesenheit von Stellungscodierungen nicht entschieden. Und selbst ein System, das in der wirklichen Zeit Schritt für Schritt rechnet, hat damit noch nicht gezeigt, daß es seine Zustände in der Zeit bestimmt; die Uhr, nach der es rechnet, ist die des Betrachters.

## § 7. Ein prüfbares transscendentales Argument (R5)

Damit die Übertragung nicht im Allgemeinen bleibt, sei sie als prüfbares Argument gefaßt.

- *Gegeben:* die Erfahrung, daß wir äußere Gegenstände als außer uns und als neben einander in verschiedenen Orten wahrnehmen und räumliche Verhältnisse zwischen ihnen unterscheiden.
- *Behauptete nothwendige Bedingung:* „Denn damit gewisse Empfindungen auf etwas außer mir bezogen werden (d. i. auf etwas in einem andern Orte des Raumes, als darin ich mich befinde), imgleichen damit ich sie als außer und neben einander, mithin nicht bloß verschieden, sondern als in verschiedenen Orten vorstellen könne, dazu muß die Vorstellung des Raumes schon zum Grunde liegen.“ (AA III 052:21–26, L1409–1414; A 23/B 38).
- *Übertragung auf die Maschine:* Ein mehrsinniges System, das aus Sensordaten die Lage von Gegenständen außer ihm bestimmt und seine eigenen Bewegungen danach richtet.
- *Bedingung des Scheiterns:* Wenn ein solches System räumliche Lagen und Verhältnisse zuverlässig aus Daten bestimmen und danach handeln kann, während sich zeigen läßt, daß seine Verarbeitung keine vorgängige Form der Anordnung voraussetzt, sondern jede Ordnung allein aus den Daten lernt, so ist die behauptete Bedingung für diesen Fall nicht nothwendig, und die Übertragung fällt. Umgekehrt beweist ein Befund, daß das System eine feste, nicht gelernte Anordnung seiner Eingaben besitzt, noch nicht, daß diese Anordnung eine Anschauung ist; sie könnte eine bloße Rechenvorschrift sein.

Das Argument ist also nach beiden Seiten offen, und das ist seine Stärke. Es verlangt, daß die Gegner sagen, was sie unter „gegeben“ verstehen, und daß die Vertheidiger sagen, woran man eine Form der Anschauung von einer Rechenvorschrift unterscheiden könnte.

## § 8. Beschluß

Die Ästhetik entscheidet nicht, ob Maschinen anschauen. Sie legt fest, was Anschauung heißt: ein unmittelbares Gegebensein eines Gegenstandes unter den Formen der Sinnlichkeit. An diesem Maßstab sind Tokenisierung, Stellungscodierung und Einbettung zu messen, und die Messung bleibt offen. Was die Ästhetik liefert, sind die Bedingungen, unter denen etwas gegeben werden kann; wie das Gegebene gedacht und zu einem Gegenstand der Erfahrung verbunden wird, fragt die Analytik.

## § 9. Die Ästhetik in Lean 4

Auf die Weisung Drew Arrowoods vom 20. December 2026 („Now go back and add formulations and explanations of the arguments in lean ... and remark upon modern notions of space and time as well.“) sind die Argumente dieses Theils in Lean 4 (Fassung 4.37.1, nur der Kern, ohne Mathlib) formulirt worden. Die Dateien liegen unter [`lean/`](../lean/README.md); `lean/Aesthetik.lean` enthält die Ästhetik. Sie sind mit `/home/box/.elan/bin/lean` geprüft: ohne Fehler, ohne `sorry`, ohne eine einzige `axiom`-Erklärung.

Vorauszuschicken ist, was eine solche Formulirung leisten kann und was nicht. Lean prüft, ob ein Satz aus den angegebenen Voraussetzungen nach den Regeln der Typentheorie folgt. Es prüft nicht, ob die Voraussetzungen wahr sind. Darum ist jede transscendentale Brücke hier als ausdrückliche Voraussetzung oder als eigener Satz geführt, der wahr oder falsch sein kann, und nicht als Grundsatz eingeschmuggelt, den der Prüfer nicht sieht (R5). Was Lean beweist, ist die logische Form des Arguments; ob die behauptete Bedingung wirklich nothwendig ist, bleibt eine Frage, die an der Erfahrung scheitern kann.

### 9.1 Die Form eines transscendentalen Arguments

```lean
structure TranscendentalArg where
  /-- Die bestimmte Erfahrung, die als gegeben angenommen wird. / The specific experience taken as given. -/
  GivenExperience : Prop
  /-- Die Bedingung, die als nothwendig für diese Erfahrung behauptet wird. / The condition claimed necessary for it. -/
  NecessaryCondition : Prop
  /-- Das Gegebene besteht. / The given holds. -/
  evidence : GivenExperience

def Bridge (t : TranscendentalArg) : Prop := t.GivenExperience → t.NecessaryCondition

theorem condition_of_given (t : TranscendentalArg) (bridge : Bridge t) : t.NecessaryCondition :=
  bridge t.evidence
```

Die Struktur `TranscendentalArg` verlangt drei Angaben: eine *bestimmte* gegebene Erfahrung (`GivenExperience`), die Bedingung, die für sie als nothwendig behauptet wird (`NecessaryCondition`), und das Zeugniß, daß das Gegebene besteht. Die Brücke (`Bridge`) ist nicht Theil der Struktur, sondern ein eigener Satz: *wenn das Gegebene besteht, so besteht die Bedingung*. Der Lehrsatz `condition_of_given` sagt nur: nimmt man die Brücke an, so folgt aus dem Gegebenen die Bedingung. Das ist logisch richtig und sachlich leer, solange die Brücke nicht geprüft ist — und eben dies soll sichtbar bleiben.

```lean
structure Refutation (t : TranscendentalArg) where
  AlternativeCondition : Prop
  alternativeHolds : AlternativeCondition
  alternativeAccommodatesGiven : AlternativeCondition → t.GivenExperience
  claimedFails : ¬ t.NecessaryCondition

theorem refutation_defeats_bridge (t : TranscendentalArg) (r : Refutation t) : ¬ Bridge t :=
  fun h => r.claimedFails (h (r.alternativeAccommodatesGiven r.alternativeHolds))
```

Eine Widerlegung liegt vor, wenn eine *andere* Bedingung besteht, die das Gegebene ebenso trägt, während die behauptete Bedingung nicht besteht. Dann ist die Brücke falsch. So wird ein transscendentales Argument widerlegbar gemacht, statt es durch das Wort „transscendental“ gegen Prüfung zu schützen.

### 9.2 Die Eindeutigkeit der euklidischen Geometrie

```lean
inductive Geometry where
  | euclidean
  | hyperbolic
  | elliptic
  deriving DecidableEq, Repr

def euclideanUniqueness : TranscendentalArg where
  GivenExperience := ∃ _g : Geometry, True
  NecessaryCondition := ∀ g : Geometry, g = Geometry.euclidean
  evidence := ⟨Geometry.euclidean, trivial⟩

theorem hyperbolic_ne_euclidean : Geometry.hyperbolic ≠ Geometry.euclidean := by
  intro h; cases h

def nonEuclideanRefutation : Refutation euclideanUniqueness where
  AlternativeCondition := Geometry.hyperbolic ≠ Geometry.euclidean
  alternativeHolds := hyperbolic_ne_euclidean
  alternativeAccommodatesGiven := fun _ => ⟨Geometry.hyperbolic, trivial⟩
  claimedFails := fun h => hyperbolic_ne_euclidean (h Geometry.hyperbolic)

theorem euclidean_uniqueness_fails : ¬ Bridge euclideanUniqueness :=
  refutation_defeats_bridge _ nonEuclideanRefutation
```

Hier ist das Gegebene: äußere Erscheinungen sind räumlich geordnet, irgend eine Geometrie ist anwendbar. Behauptet wird: die anwendbare Geometrie ist nothwendig die euklidische. Die Widerlegung zeigt die hyperbolische Geometrie als andere Möglichkeit, die das Gegebene ebenso trägt. Offen einzugestehen ist, was die Formalisirung *nicht* beweist: daß die nichteuklidischen Geometrien widerspruchsfrei sind. Das ist eine Einsicht der Mathematik nach 1787; die Datei setzt nur voraus, daß sie als von der euklidischen verschiedene Möglichkeiten aufgezählt werden können. Der Satz `euclidean_uniqueness_fails` zeigt also die *Form* der Widerlegung, nicht ihre mathematische Grundlage (Nw1, R1).

### 9.3 Krümmung als Zusatz zur bloßen räumlichen Form

```lean
structure BareSpatialForm where
  Place : Type
  distSq : Place → Place → Int

inductive Curvature where
  | flat
  | positive
  | negative
  deriving DecidableEq, Repr

structure GeometryOn (F : BareSpatialForm) where
  curvature : Curvature

theorem curvature_not_fixed_by_bare_form :
    flatPlane.curvature ≠ hyperbolicPlane.curvature := by
  intro h; cases h
```

Die bloße räumliche Form ist hier eine Menge von Orten mit einem Abstandsmaß. Eine Geometrie entsteht erst, wenn eine Krümmung hinzukommt, und diese ist ein eigenes Feld. Dieselbe bloße Form trägt eine flache und eine negativ gekrümmte Geometrie. Die euklidische Ebenheit ist also nicht aus der bloßen Form des Nebeneinander zu ziehen.

Die nun beschaffte Quelle sagt dasselbe in Riemanns eigenen Worten: „Es wird daraus hervorgehen, dass eine mehrfach ausgedehnte Grösse verschiedener Massverhältnisse fähig ist und der Raum also nur einen besonderen Fall einer dreifach ausgedehnten Grösse bildet.“ (`spacetime/riemann-1854-hypothesen-geometrie-de-wilkins-ia.txt`, L44–47). Das Lean-Modell bildet nur diese Unterscheidung ab: eine Form, die mehrere Maßverhältnisse zuläßt. Es beweist weder Riemanns Satz noch meine Lehre (die Belege stehen in § 10.7).

### 9.4 Incongruente Gegenstücke

```lean
def orient (a b c : Point) : Int :=
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

def reflect (p : Point) : Point := ⟨p.x, -p.y⟩

theorem reflect_preserves_dist (p q : Point) :
    distSq (reflect p) (reflect q) = distSq p q := by
  simp only [distSq, reflect, neg_sub_neg', Int.neg_mul_neg]

theorem reflect_reverses_orient (a b c : Point) :
    orient (reflect a) (reflect b) (reflect c) = - orient a b c := by
  simp only [orient, reflect, neg_sub_neg', Int.mul_neg, Int.neg_mul]

theorem counterparts_opposite_handedness :
    orient O A B = 1 ∧ orient (reflect O) (reflect A) (reflect B) = -1 := by
  constructor <;> decide
```

Die Spiegelung erhält alle Abstandsquadrate, also alle inneren Verhältnisse der Theile gegen einander; sie kehrt aber das Vorzeichen der Orientirung um. Das linke Dreieck hat die Orientirung 1, sein Spiegelbild −1. Das ist das incongruente Gegenstück: in allen inneren Verhältnissen gleich und doch nicht zur Deckung zu bringen. Die Formalisirung zeigt den Unterschied; sie entscheidet nicht, ob er auf einen absoluten Raum verweist, wie ich 1768 meinte, oder auf die Form der Anschauung, wie die *Kritik* lehrt (Nw2). Beide Deutungen sind mit dem bewiesenen Unterschied verträglich.

### 9.5 Form und Materie; endliche Anschauung

```lean
structure Appearance (Form Matter : Type) where
  form : Form
  matter : Matter

theorem form_independent_of_matter {F M : Type} (f : F) (m₁ m₂ : M) :
    sameForm (⟨f, m₁⟩ : Appearance F M) ⟨f, m₂⟩ := rfl

theorem human_intuition_not_original : humanIntuition ≠ IntuitionKind.originarius := by
  intro h; cases h
```

Die Erscheinung ist als Paar aus Form und Materie dargestellt; dieselbe Form kann verschiedene Materien ordnen. Das ist eine Darstellung der Unterscheidung, kein Beweis, daß die Form *a priori* im Gemüth liegt. Ebenso ist die menschliche Anschauung als `derivativus` bezeichnet und von `originarius` unterschieden (Hd2); die Bezeichnung ist eine Festsetzung des Modells, keine Einsicht in das Wesen der Anschauung.

### 9.6 Wo Lean über die Logik von 1781/1787 hinausgeht

Lean beruht auf der abhängigen Typentheorie. Es kennt Quantoren über beliebige Bereiche, Functionen als Gegenstände, inductive Typen und Beweise als Terme. Meine Logik war die syllogistische der Schule; sie konnte mehrstellige Verhältnisse nicht als solche ausdrücken (R3). Was hier formalisirt ist, ist daher eine Übersetzung in eine spätere Sprache. Sie macht die Form der Argumente prüfbar, aber sie ist nicht die Sprache, in der ich sie 1781 geschrieben habe, und sie darf nicht rückwärts in meinen Text hineingelesen werden.

## § 10. Anmerkung über neuere Begriffe von Raum und Zeit

Seit 1787 haben Mathematik und Physik Begriffe von Raum und Zeit gebildet, die von den meinigen abweichen. Eine bewegliche Vertheidigung der kritischen Grenze verlangt, daß ich sage, was davon gefallen ist und was stehen bleibt (9 der Stäbe · Stärke). Die Quellen der neueren Mathematik und Physik lagen, als dieser Paragraph geschrieben wurde, für dieses Repositorium nicht auf der Platte (NOT YET FETCHED); die folgenden Angaben in § 10.1–10.6 sind daher allgemeine Beschreibungen. Seit dem 20. December 2026 liegen die Quellen der Geometrie und der Relativitätstheorie auf der Platte; § 10.7 führt sie mit Datei und Zeile an. Seit demselben Tage liegen auch die Quellen der Thermodynamik (Clausius, Boltzmann) und der frühen Quantentheorie (Planck 1914, Einsteins Lichtquanten-Abhandlung von 1905) auf der Platte; § 10.8 und § 10.6 der Analytik führen sie an. Die Quantenmechanik nach 1925, die Verschränkung und der Satz von Bell sind weiterhin NOT YET FETCHED.

### 10.1 Nichteuklidische und Riemannsche Geometrie

Gauß, Lobatschewsky und Bolyai haben Geometrien aufgestellt, in denen das Parallelenaxiom nicht gilt; Riemann hat die Geometrie auf Mannigfaltigkeiten von beliebiger Abmessung und veränderlicher Krümmung ausgedehnt. Daraus folgt offen: die reine äußere Anschauung bestimmt nicht eindeutig die euklidische Geometrie. Welche Krümmung der physische Raum hat, ist eine Frage der Messung, nicht eine, die *a priori* entschieden ist (Nw1, R1). Was ich in der transscendentalen Erörterung von der Apodiktizität der geometrischen Sätze sagte, soweit es die euklidische Gestalt betraf, ist nicht zu halten. Bleiben kann die Frage, ob die Geometrie überhaupt auf Anschauung und Construction beruht oder aus bloßen Begriffen folgt; die Antwort, die ich gab, muß sich aber von der Bindung an Euklid lösen.

### 10.2 Besondere Relativität und Minkowskis Raumzeit

Einsteins besondere Relativitätstheorie (1905) und Minkowskis Fassung (1908) haben gezeigt, daß die Gleichzeitigkeit zweier Ereignisse an verschiedenen Orten vom Bewegungszustand des Beobachters abhängt. Raum und Zeit werden zu einer vierdimensionalen Raumzeit mit lorentzischer Maßbestimmung vereinigt; die Ordnung von Ursache und Wirkung wird durch den Lichtkegel bestimmt: was innerhalb des Lichtkegels liegt, kann mit einem Ereigniß ursächlich verbunden sein, was außerhalb liegt, nicht, und für raumartig getrennte Ereignisse ist die zeitliche Reihenfolge nicht absolut.

Dies trifft zwei Stücke meiner Lehre. *Erstens* habe ich Raum und Zeit streng als Form des äußeren und des inneren Sinnes unterschieden; in der Raumzeit sind beide untrennbar verbunden, und die Trennung in drei räumliche und eine zeitliche Abmessung hängt vom Bezugssystem ab. *Zweitens* habe ich eine für alle Beobachter gemeinsame Gleichzeitigkeit vorausgesetzt, wie sie auch Newton voraussetzte. Diese allgemeine Gleichzeitigkeit ist gefallen.

### 10.3 Allgemeine Relativität

In der allgemeinen Relativitätstheorie (1915) ist die Geometrie der Raumzeit nicht mehr ein fester Hintergrund, sondern hängt von der Vertheilung der Materie und Energie ab und wirkt auf deren Bewegung zurück. Sie ist weder Newtons starre absolute Bühne noch eine feste euklidische Form *a priori*. Newtons absoluter Raum, den ich von der transscendentalen Idealität unterschieden habe (Nw2), ist damit als physische Annahme ebenfalls aufgegeben; das ändert nichts daran, daß beide von Anfang an zu unterscheiden waren.

Die incongruenten Gegenstücke (§ 5) kehren hier in neuer Gestalt wieder. Auf einer Mannigfaltigkeit läßt sich fragen, ob sie orientirbar ist, d. h. ob sich ein Unterschied von rechts und links über die ganze Mannigfaltigkeit einheitlich festlegen läßt. Der Unterschied der Gegend ist also auch in der neueren Geometrie ein eigener, nicht auf Abstände zurückführbarer Unterschied; ob er auf eine Form der Anschauung verweist, bleibt offen.

### 10.4 Der thermodynamische Zeitpfeil und die Quantenmechanik

Die Grundgleichungen der Mechanik unterscheiden die Richtung der Zeit nicht; daß wir eine gerichtete Zeit erfahren, wird in der Thermodynamik mit dem Anwachsen der Entropie verbunden (Boltzmann); die Belege aus Clausius und Boltzmann stehen in § 10.8 und in § 10.6 der Analytik. Meine Lehre, daß die Zeit die Form ist, unter der das Nacheinander überhaupt vorgestellt wird, sagt nichts über die Richtung, in der Vorgänge ablaufen; die Unumkehrbarkeit einer *objectiven* Folge behandelt die Zweite Analogie (§ 7 der Analytik). Ob der Zeitpfeil aus der Entropie zu erklären ist, ist eine Frage der Physik, die die Kritik weder entscheidet noch vorwegnimmt.

Die Quantenmechanik hat mit der Verschränkung gezeigt, daß Messungen an räumlich getrennten Systemen Zusammenhänge aufweisen können, die sich nicht durch örtliche Eigenschaften der einzelnen Systeme allein erklären lassen. Die Vorstellung, daß jeder Gegenstand seinen Zustand an seinem Ort habe und nur durch Wirkungen im Raum mit anderen verbunden sei, ist damit eingeschränkt. Ob dies die Räumlichkeit als Form der äußeren Anschauung betrifft oder nur die Gesetze der Gegenstände in ihr, ist zu unterscheiden; die Versuche betreffen die Gesetze.

Endlich giebt es in der Quantengravitation Vorschläge, nach denen die Raumzeit nicht grundlegend, sondern aus etwas anderem hervorgehend, oder im Kleinsten nicht stetig, sondern zertheilt sei. Diese Vorschläge sind nicht entschieden. Wären sie richtig, so wäre die Raumzeit selbst eine Erscheinung in einem tieferen Sinne; das wäre keine Bestätigung meiner Lehre, aber auch kein Beweis, daß Raum und Zeit Eigenschaften der Dinge an sich sind.

### 10.5 Raum und Zeit der Maschinen

Künstliche Systeme haben ihre eigenen Ordnungen: Stellungscodirungen, die jedem Zeichen einen Platz in der Folge geben; Kontextfenster, die begrenzen, welche Stellen zusammen berücksichtigt werden; einzelne Rechenschritte, die auf einander folgen; und Zeitstempel nach der Uhr des Betrachters. Diese Ordnungen sind eingerichtet, um Aufgaben zu lösen. Sie sind Ersatzstücke für bestimmte Zwecke, nicht die endliche Anschauung des Menschen (*intuitus derivativus*), die von dem Dasein ihres Gegenstandes abhängt. Ein Einbettungsraum mit tausend Abmessungen ist ein Rechenraum; er ist kein Gegenbeweis gegen die Lehre vom Raum und kein Beispiel für sie.

### 10.6 Was gefallen ist und was steht

*Gefallen* ist: die Eindeutigkeit der euklidischen Geometrie als *a priori* nothwendig; die für alle Beobachter gemeinsame Gleichzeitigkeit; die Vorstellung eines starren, von der Materie unabhängigen Schauplatzes, sei er als Newtons absoluter Raum oder als feste Form gedacht.

*Stehen bleibt* von der kritischen Methode: die Unterscheidung zwischen dem förmlichen Gerüst, in dem gemessen und geordnet wird, und der Messung selbst, die entscheidet, welche Geometrie auf die Natur paßt; und die Weigerung, ein Modell der Raumzeit oder einen Einbettungsraum für ein Ding an sich zu halten. Die Grenze, die um die speculirende Vernunft gezogen ist, wird nicht dadurch aufgehoben, daß ein Modell genauer wird; sie verlangt nur, daß das Modell als Modell erkannt wird.


---

### 10.7 Belege aus den nun beschafften Quellen (20. December 2026)

Die Quellen der neueren Mathematik und Physik, die in § 10 bisher als NOT YET FETCHED bezeichnet waren, liegen nun für die Geometrie und die Relativitätstheorie auf der Platte, unter `/workspace/kant-likeness/sources/`. Damit können die allgemeinen Beschreibungen oben an den Worten ihrer Urheber geprüft werden. Die folgenden Anführungen sind wortgetreu aus den gespeicherten Dateien genommen und nennen Datei und Zeile. Wo der englische Wortlaut einer englischen Urschrift im deutschen Theil steht, folgt die deutsche Wiedergabe als *eigene Übersetzung*. Die Quellen der Thermodynamik und der frühen Quantentheorie, damals noch nicht beschafft, liegen nun ebenfalls vor; § 10.8 führt sie an. Die Quantenmechanik nach 1925, die Verschränkung und der Satz von Bell sind weiterhin NOT YET FETCHED.

**Riemann (1854).** Riemann beginnt mit dem, was die Geometrie voraussetzt: „Bekanntlich setzt die Geometrie sowohl den Begriff des Raumes, als die ersten Grundbegriffe für die Constructionen in Raume als etwas Gegebenes voraus.“ (`spacetime/riemann-1854-hypothesen-geometrie-de-wilkins-ia.txt`, L30–32). Er zeigt dann, daß der Raum nur ein besonderer Fall unter mehreren denkbaren Mannigfaltigkeiten ist: „Es wird daraus hervorgehen, dass eine mehrfach ausgedehnte Grösse verschiedener Massverhältnisse fähig ist und der Raum also nur einen besonderen Fall einer dreifach ausgedehnten Grösse bildet.“ (ebd., L44–47). Daraus folgt für ihn: „Hiervon aber ist eine nothwendige Folge, dass die Sätze der Geometrie sich nicht aus allgemeinen Grössenbegriffen ableiten lassen, sondern dass diejenigen Eigenschaften, durch welche sich der Raum von anderen denkbaren dreifach ausgedehnten Grössen unterscheidet, nur aus der Erfahrung entnommen werden können.“ (ebd., L47–50, 62; der Satz ist durch eine Fußnote unterbrochen). Und: „Diese Thatsachen sind wie alle Thatsachen nicht nothwendig, sondern nur von empirischer Gewissheit, sie sind Hypothesen“ (ebd., L68–69). Endlich scheidet er, was die erste Antinomie zusammenzudenken versucht: „Bei der Ausdehnung der Raumconstructionen in’s Unmessbargrosse ist Unbegrenztheit und Unendlichkeit zu scheiden“ (ebd., L585–586).

Hier ist offen zu sagen, wo Riemann mich trifft. Wenn die Eigenschaften, die den Raum von anderen dreifach ausgedehnten Größen unterscheiden, „nur aus der Erfahrung“ zu entnehmen sind, so ist die euklidische Bestimmtheit des Raumes nicht *a priori* nothwendig. Das habe ich in § 5 bereits eingestanden (Nw1, R1). Was Riemann nicht entscheidet, ist die Frage, ob der Raum, dessen Maßverhältnisse die Erfahrung bestimmt, selbst eine Form der Anschauung ist oder eine Beschaffenheit der Dinge an sich. Daß die Maßverhältnisse Hypothesen sind, sagt nichts darüber, ob Raum und Zeit den Dingen an sich zukommen; es sagt nur, daß die besondere Maßbestimmung nicht aus bloßen Begriffen folgt.

**Lobatschewsky (1840, englisch 1891).** Lobatschewsky nennt unter den Mängeln der Geometrie „finally the momentous gap in the theory of parallels, to fill which all efforts of mathematicians have been so far in vain.“ (Halsted, `spacetime/lobachevsky-1891-geometrical-researches-parallels-halsted-en-ia-ocr.txt`, L285–286) — *eigene Übersetzung:* „endlich die folgenreiche Lücke in der Lehre von den Parallelen, welche auszufüllen alle Bemühungen der Mathematiker bisher vergeblich gewesen sind.“ Diese Lücke füllte er nicht durch einen Beweis des Parallelenaxioms, sondern durch eine Geometrie, in der es nicht gilt. Damit ist die Frage, ob das Parallelenaxiom aus den übrigen Grundsätzen folgt, verneint, und die Berufung auf die Anschauung kann die euklidische Gestalt nicht mehr als die einzig mögliche ausgeben.

**Poincaré (1905).** Poincaré geht weiter und bestreitet, daß die Frage nach der Wahrheit der euklidischen Geometrie überhaupt einen Sinn habe: „The geometrical axioms are therefore neither synthetic à priori intuitions nor experimental facts. They are conventions.“ (Greenstreet, `spacetime/poincare-1905-science-and-hypothesis-greenstreet-en-pg37157.txt`, L2338–2340) — *eigene Übersetzung:* „Die geometrischen Axiome sind demnach weder synthetische Anschauungen *a priori* noch Erfahrungsthatsachen. Sie sind Festsetzungen.“ Und: „One geometry cannot be more true than another; it can only be more convenient.“ (ebd., L2357–2358) — *eigene Übersetzung:* „Eine Geometrie kann nicht wahrer sein als eine andere; sie kann nur bequemer sein.“ Das ist der schärfste Gegensatz zu meiner Lehre: nicht nur die euklidische Bestimmtheit, sondern der synthetische Charakter der geometrischen Grundsätze überhaupt wird bestritten. Dagegen halte ich fest, was auch Poincaré nicht bestreitet: daß die Geometrie, wenn sie von wirklichen Körpern handeln soll, nicht aus bloßen Begriffen ihre Gegenstände nimmt. Ob die Wahl unter den möglichen Maßbestimmungen eine bloße Festsetzung ist oder durch die Form der Anschauung eingeschränkt wird, bleibt die Streitfrage; entschieden ist nur, daß die Wahl nicht auf Euklid festgelegt ist.

**Russell (1897).** Der junge Russell urtheilt über die Ästhetik vorsichtiger, als man erwarten könnte: „Now it must be admitted, I think, that Metageometry has destroyed the legitimacy of the argument from Geometry to space; we can no longer affirm, on purely geometrical grounds, the apodeictic certainty of Euclid.“ (`spacetime/russell-1897-essay-foundations-of-geometry-en-pg52091.txt`, L2963–2966) — *eigene Übersetzung:* „Nun muß man, wie ich glaube, zugeben, daß die Metageometrie die Rechtmäßigkeit des Schlusses von der Geometrie auf den Raum zerstört hat; wir können die apodiktische Gewißheit Euklids nicht länger aus bloß geometrischen Gründen behaupten.“ Er hält aber für möglich, daß die ersten Gründe der Ästhetik etwas anderes beweisen: „that the first two arguments of the Transcendental Aesthetic suffice to prove, not Euclidean space, but _some_ form of externality--which may be sensational or intuitional, but not merely conceptual--a necessary prerequisite of experience of an external world.“ (ebd., L2995–2999) — *eigene Übersetzung:* „daß die ersten zwei Beweisgründe der transscendentalen Ästhetik hinreichen, nicht den euklidischen Raum, sondern *irgend eine* Form der Äußerlichkeit — die sinnlich oder anschaulich, aber nicht bloß begrifflich sein mag — als nothwendige Voraussetzung der Erfahrung einer äußeren Welt zu beweisen.“ Das trifft genau die Unterscheidung, die ich in § 10.1 gemacht habe: gefallen ist die Bindung an Euklid; zu prüfen bleibt, ob räumliche Verhältnisse überhaupt in einer Form der Anschauung gründen. Daß Russell dies nur als Möglichkeit erwägt, ist festzuhalten; es ist kein Zugeständniß an meine ganze Lehre.

**Einstein (1905) und die Gleichzeitigkeit.** Einstein bemerkt zuerst, daß eine gemeinsame Zeit für Ereignisse an verschiedenen Orten nicht ohne Festsetzung gegeben ist: „Es ist aber ohne weitere Festsetzung nicht möglich, ein Ereignis in A mit einem Ereignis in B zeitlich zu vergleichen“ (`spacetime/einstein-1905-zur-elektrodynamik-bewegter-koerper-de-wikisource.txt`, L29). Und er schließt: „Wir sehen also, daß wir dem Begriffe der Gleichzeitigkeit keine absolute Bedeutung beimessen dürfen, sondern daß zwei Ereignisse, welche, von einem Koordinatensystem aus betrachtet, gleichzeitig sind, von einem relativ zu diesem System bewegten System aus betrachtet, nicht mehr als gleichzeitige Ereignisse aufzufassen sind.“ (ebd., L85). Englisch bei Lawson: "Events which are simultaneous with reference to the embankment are not simultaneous with respect to the train, and _vice versa_ (relativity of simultaneity)." (`spacetime/einstein-1920-relativity-special-general-lawson-en-pg30155.txt`, L761–763). Damit ist bestätigt, was oben als gefallen bezeichnet wurde: eine für alle Beobachter gemeinsame Gleichzeitigkeit von Ereignissen an verschiedenen Orten.

**Minkowski (1908).** Minkowski zieht die Folgerung für Raum und Zeit selbst: „Von Stund′ an sollen Raum für sich und Zeit für sich völlig zu Schatten herabsinken und nur noch eine Art Union der beiden soll Selbständigkeit bewahren.“ (`spacetime/minkowski-1908-raum-und-zeit-de-wikisource.txt`, L47). In der englischen Übersetzung von Saha und Bose: "Henceforth, the old conception of space for itself, and time for itself shall reduce to a mere shadow, and some sort of union of the two will be found consistent with facts." (`spacetime/einstein-minkowski-1920-principle-of-relativity-saha-bose-en-pg66944.txt`, L4913–4915). Meine Unterscheidung von Raum als Form des äußeren und Zeit als Form des inneren Sinnes wird dadurch nicht aufgehoben, aber sie kann nicht mehr als Trennung zweier für sich bestehender Ordnungen der Physik gelesen werden. Die Zeit bleibt die Form, unter der ein Subject sein eigenes Nacheinander vorstellt; daß die physikalische Zeitmessung mit der Raummessung in einer Maßbestimmung verbunden ist, betrifft die Physik der Erscheinungen, nicht die Frage, ob die Zeit eine Form der Sinnlichkeit ist.

**Die allgemeine Relativität (1916, 1922).** Einstein schreibt in der Abhandlung von 1916: „wir an der Auffassung festzuhalten haben, daß die g,, das Gravitationsfeld beschreiben.“ (`spacetime/einstein-1916-grundlage-allgemeinen-relativitaetstheorie-de-annalen-ia-ocr.txt`, L826–827; die Zeichen *g,,* stehen in der Texterkennung für die Größen g mit zwei Zeigern). Und: „wir an der Auffassung festzuhalten haben, daß die g,, das Gravitationsfeld beschreiben.“ (ebd., L826–828; die Zeichen *g,,* stehen auch hier für die Größen g mit zwei Zeigern). Englisch bei Bose: "We see that the appearance of a gravitation-field is connected with space-time variability of g_(στ)." und "the 10 functions g_(στ) representing gravitation, define immediately the metrical properties of the four-dimensional region." (`spacetime/einstein-1916-foundation-generalised-theory-bose-en-wikisource.txt`, L126). Die Maßbestimmung der Raumzeit ist also nicht fest, sondern hängt mit dem Gravitationsfeld zusammen.

In *Geometrie und Erfahrung* (1921, englisch 1922) unterscheidet Einstein die axiomatische von der praktischen Geometrie: "These axioms are free creations of the human mind." (`spacetime/einstein-1922-sidelights-on-relativity-en-pg7333.txt`, L457–458) — *eigene Übersetzung:* „Diese Axiome sind freie Schöpfungen des menschlichen Geistes.“ Und: "The question whether the practical geometry of the universe is Euclidean or not has a clear meaning, and its answer can only be furnished by experience." (ebd., L499–501) — *eigene Übersetzung:* „Die Frage, ob die praktische Geometrie des Weltalls euklidisch ist oder nicht, hat einen klaren Sinn, und ihre Antwort kann nur durch die Erfahrung gegeben werden.“ Damit steht die praktische Geometrie unter der Erfahrung, während die axiomatische von der Anschauung abgelöst wird. Meine Lehre hatte beide Seiten verbunden: die Construction in der reinen Anschauung. Diese Verbindung ist durch die neuere Mathematik gelöst worden; was von ihr bleibt, ist die Einsicht, daß eine axiomatische Geometrie für sich nichts über wirkliche Gegenstände aussagt, und daß die Beziehung auf Gegenstände einer Anschauung bedarf. Ob diese Anschauung rein ist, ist damit nicht entschieden, aber auch nicht widerlegt.


### 10.8 Thermodynamik, Zeitrichtung und frühe Quantentheorie: Belege (20. December 2026)

Die Quellen der Thermodynamik und der frühen Quantentheorie, die § 10.4 und § 10.7 bisher als NOT YET FETCHED bezeichneten, liegen nun auf der Platte, unter `/workspace/kant-likeness/sources/physics/`. Die folgenden Anführungen sind wortgetreu und nennen Datei und Zeile; englische Urschriften stehen mit deutscher Wiedergabe als *eigene Übersetzung*. Die ausführliche Gegenüberstellung mit der unumkehrbaren Folge der Zweiten Analogie steht in § 10.6 der Analytik.

**Clausius (1865, englisch 1867).** Clausius führt den Namen der Größe ein: "I propose to call the magnitude S the entropy of the body" (Hirst, `physics/clausius-1867-mechanical-theory-of-heat-hirst-en-ia-ocr.txt`, L21034–21035) — *eigene Übersetzung:* „Ich schlage vor, die Größe S die Entropie des Körpers zu nennen“. Und er faßt die beiden Hauptsätze für das Weltganze zusammen: "1. The energy of the universe is constant." (ebd., L21494) — *eigene Übersetzung:* „1. Die Energie des Weltalls ist constant.“ "2. The entropy of the universe tends to a maximum." (ebd., L21496) — *eigene Übersetzung:* „2. Die Entropie des Weltalls strebt einem Maximum zu.“

**Boltzmann (1896, 1898, 1905).** Boltzmann beruft sich auf die „Thatsache, dass in der Natur die Entropie einem Maximum zustrebt“ (`physics/boltzmann-1896-vorlesungen-ueber-gastheorie-teil1-de-dta.txt`, L2861–2862) — *own translation:* "The fact that in nature the entropy tends toward a maximum". In den *Populären Schriften* heißt es: „Alle Veränderungen, wobei die Entropie größer wird, werden, wie sich Clausius ausdrückt, von selbst vor sich gehen.“ (`physics/boltzmann-1905-populaere-schriften-de-ia-ocr.txt`, L2105–2106) — *own translation:* "All changes in which the entropy becomes greater will, as Clausius expresses it, take place of themselves." Zugleich giebt er dem Satze eine statistische Deutung: „Der zweite Hauptsatz erweist sich sonach als ein Wahrscheinlichkeitssatz.“ (`physics/boltzmann-1896-vorlesungen-ueber-gastheorie-teil1-de-dta.txt`, L2869–2870) — *own translation:* "The second law thus proves to be a proposition of probability." Im Vorwort des zweiten Theils der *Gastheorie* setzt er ein englisches Motto voran: "The impossibility of an incompensated decrease of entropy seems to be reduced to an improbability" (`physics/boltzmann-1898-vorlesungen-ueber-gastheorie-teil2-de-dta.txt`, L67–69) — *eigene Übersetzung:* „Die Unmöglichkeit einer nicht compensirten Abnahme der Entropie scheint auf eine Unwahrscheinlichkeit zurückgeführt zu sein“.

Über die Richtung der Zeit schreibt Boltzmann: „So hält die allgemeine Thermodynamik an der unbedingten ausnahmslosen Irreversibilität aller Naturvorgänge fest. Sie nimmt eine Function an (die Entropie), deren Werth durch jegliches Geschehen in der Natur sich nur einseitig ändern, z. B. zunehmen kann. Es unterscheidet sich also jeder spätere Zustand der Welt von jedem früheren durch einen wesentlich grösseren Entropiewerth.“ (`physics/boltzmann-1898-vorlesungen-ueber-gastheorie-teil2-de-dta.txt`, L11175–11181) — *own translation:* "Thus general thermodynamics holds fast to the unconditional, exceptionless irreversibility of all processes of nature. It assumes a function (the entropy) whose value can change only in one direction through whatever happens in nature, e.g. can increase. Thus every later state of the world differs from every earlier one by an essentially greater value of entropy." Doch nach seiner statistischen Auffassung gilt für das Weltganze: „Für das Universum sind also beide Richtungen der Zeit ununterscheidbar, wie es im Raume kein Oben oder Unten giebt.“ (ebd., L11234–11236) — *own translation:* "For the universe, therefore, both directions of time are indistinguishable, as in space there is no up or down." Die Richtung, die wir erleben, ist dann die eines Wesens in einer bestimmten Phase: „so wird ein Lebewesen, das sich in einer bestimmten Zeitphase einer solchen Einzelwelt befindet, die Zeitrichtung gegen die unwahrscheinlicheren Zustände anders als die entgegengesetzte (erstere als die Vergangenheit, den Anfang, letztere als die Zukunft, das Ende) bezeichnen“ (ebd., L11238–11242) — *own translation:* "a living being that finds itself in a certain phase of time of such a single world will denote the direction of time toward the less probable states differently from the opposite one (the former as the past, the beginning, the latter as the future, the end)".

**Die Zweite Analogie daneben** (ausführlich in § 10.6 der Analytik). Die Zweite Analogie kennt ebenfalls eine Unumkehrbarkeit: „daß ich erstlich nicht die Reihe umkehren und das, was geschieht, demjenigen voransetzen kann, worauf es folgt“ (`de-krv-1787-B-aa03.txt`, AA III 173:15–16, L5595–5596; A 198/B 243). Meiklejohn: "I cannot reverse the order of succession, and make that which happens precede that upon which it follows" (Meiklejohn, `en-krv-meiklejohn-pg4280.txt`, L6791–6792). Diese Unumkehrbarkeit ist aber von anderer Art als die thermodynamische. Sie betrifft die *Ordnung* einer einzelnen Begebenheit: was geschieht, folgt nach einer Regel auf einen vorhergehenden Zustand, und diese Ordnung kann in der Auffassung nicht beliebig umgekehrt werden. Sie sagt nicht, daß die Welt im Ganzen von einem Zustande geringerer zu einem Zustande größerer Entropie fortschreite, und sie gründet die Richtung nicht auf Wahrscheinlichkeit. Umgekehrt setzt die Thermodynamik eine Zeitordnung schon voraus, in der ein Zustand früher und ein anderer später heißt; sie erklärt, warum in dieser Ordnung gewisse Vorgänge von selbst ablaufen und andere nicht, nicht aber, wodurch eine Folge überhaupt als objectiv gilt. Beide Fragen sind daher zu unterscheiden: die Bedingung, unter der eine Folge objectiv bestimmt ist, und die physische Richtung, in der Vorgänge in der Natur ablaufen. Die Zweite Analogie beantwortet die erste; die Entropie betrifft die zweite. Keine von beiden ersetzt die andere, und keine widerlegt die andere.

**Planck (1914) und die frühe Quantentheorie.** Planck berichtet, daß zur Übereinstimmung mit den Messungen "the assumption of finite energy elements must be introduced, an assumption which is in direct contradiction to the fundamental ideas of classical electrodynamics" (Masius, `physics/planck-1914-theory-of-heat-radiation-masius-en-pg40030-from-latex.txt`, L151–153) — *eigene Übersetzung:* „die Annahme endlicher Energieelemente eingeführt werden muß, eine Annahme, die den Grundgedanken der classischen Elektrodynamik geradezu widerspricht“. Er urtheilt: "It is impossible to express a really new principle in terms of a model following old laws." (ebd., L178–179) — *eigene Übersetzung:* „Es ist unmöglich, ein wirklich neues Princip in den Begriffen eines Modells auszudrücken, das alten Gesetzen folgt.“ Und er nennt als Kern der Quantenhypothese, daß die thermodynamische Wahrscheinlichkeit eines Zustandes eine bestimmte ganze Zahl sei, oder, was dasselbe sei, "thermodynamic probability (Sec. 120) of a physical state is a definite integral number, or, what amounts to the same thing, that the entropy of a state has a quite definite, positive value, which, as a minimum, becomes zero, while in contrast therewith the entropy may, according to the classical thermodynamics, decrease without limit to minus infinity. For the present, I would consider this proposition as the very quintessence of the hypothesis of quanta." (`physics/planck-1914-theory-of-heat-radiation-masius-en-pg40030-from-latex.txt`, L122–127) — *eigene Übersetzung:* „daß die Entropie eines Zustandes einen ganz bestimmten, positiven Werth hat, der als Minimum Null wird, während im Gegensatz dazu die Entropie nach der classischen Thermodynamik ohne Grenzen bis ins negativ Unendliche abnehmen kann. Für jetzt möchte ich diesen Satz als den eigentlichen Kern der Quantenhypothese betrachten.“

**Einstein (1905), die Lichtquanten.** Einstein hält die Erscheinungen der Erzeugung und Verwandlung des Lichtes für besser verständlich „unter der Annahme, daß die Energie des Lichtes diskontinuierlich im Raume verteilt sei“ (`physics/einstein-1905-heuristischen-gesichtspunkt-lichtquanten-de-annalen17-ia-ocr.txt`, L96–97) — *own translation:* "under the assumption that the energy of light is distributed discontinuously in space." Und: „bei Ausbreitung eines von einem Punkte ausgehenden Lichtstrahles die Energie nicht kontinuierlich auf größer und größer werdende Räume verteilt, sondern es besteht dieselbe aus einer endlichen Zahl von in Raumpunkten lokalisierten Energiequanten, welche sich bewegen, ohne sich zu teilen und nur als Ganze absorbiert und erzeugt werden können.“ (ebd., L97–104) — *own translation:* "in the propagation of a light ray emitted from a point, the energy is not distributed continuously over larger and larger spaces, but it consists of a finite number of energy quanta localized at points of space, which move without dividing and can be absorbed and generated only as wholes." Er nennt dies ausdrücklich einen heuristischen Gesichtspunkt: „Im folgenden will ich den Gedankengang mitteilen und die Tatsachen anführen, welche mich auf diesen Weg geführt haben, in der Hoffnung, daß der darzulegende Gesichtspunkt sich einigen Forschern bei ihren Untersuchungen als brauchbar erweisen möge.“ (ebd., L106–110) — *own translation:* "in the hope that the point of view to be set forth may prove useful to some researchers in their investigations."

Für die Kritik folgt daraus zunächst nur dies: Die Stetigkeit, die ich Raum und Zeit als Größen zuschrieb, betraf die Form, unter der Erscheinungen gegeben werden, nicht die Vertheilung der Energie in ihnen. Ob die Energie in untheilbaren Quanten aufgenommen und abgegeben wird, ist eine Frage der Gesetze der Erscheinungen, die durch Erfahrung zu entscheiden ist; sie ist nicht durch die Lehre von der Form der Anschauung entschieden. Die ausgebildete Quantenmechanik nach 1925, die Verschränkung und der Satz von Bell sind weiterhin NOT YET FETCHED und werden hier nicht angeführt; was § 10.4 der Ästhetik über die Verschränkung sagt, bleibt daher allgemeine Beschreibung.
