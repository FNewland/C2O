# Chapitre 19 — Urgences, fin de vie et retrait de service

> **Prérequis recommandés.** Chapitre 17 (la méthode d'anomalie, l'échelle d'escalade et la frontière entre contingence et urgence) et chapitre 4, §4.4.5 (l'autorité directe du directeur de vol). Pour la fin de vie : *Conception concourante d'engins spatiaux*, chapitre 3, §3.6 (réduction des débris spatiaux : les lignes directrices et les options de retrait au niveau de la conception) ; ISO 24113:2023 (*Space systems — Space debris mitigation requirements*) ; les lignes directrices de l'IADC relatives à la réduction des débris spatiaux (IADC-02-01 Rev. 4, 2025). La fiche de retrait NOM-014 est reproduite avec les fiches de routine au chapitre 16.

Ce chapitre traite des deux situations dans lesquelles l'équipe d'exploitation agit avec la plus faible marge d'erreur. Une urgence est une anomalie dans laquelle attendre est en soi un risque ; le directeur de vol prend la conduite directe et l'équipe exécute une fiche d'urgence pendant le passage en cours. La fin de vie est à l'opposé par son tempo, planifiée des mois à l'avance, mais elle partage la même propriété : la plupart de ses actions sont irréversibles, et la dernière ne peut même pas être vérifiée. Le chapitre décrit d'abord comment une urgence est traitée et reproduit les six fiches d'urgence d'EOSAT-1. Il passe ensuite à la fin de vie : la décision, les règles que doit respecter un satellite sous licence canadienne en orbite basse (LEO), la capacité de retrait réelle d'EOSAT-1, la passivation, l'arrêt des émissions et les rapports qui clôturent la mission. Il se termine par trois nouvelles fiches de fin de vie et deux cas publics.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire comment l'autorité, les effectifs et le rythme changent quand le directeur de vol prend la conduite directe lors d'une urgence, et comment la conduite est restituée
2. Choisir la fiche d'urgence d'EOSAT-1 correspondant à un ensemble d'indicateurs et énoncer la condition qui y met fin
3. Lister les obligations de fin de vie d'un satellite LEO sous licence canadienne et traduire chacune en action d'exploitation et en fiche
4. Évaluer si un engin spatial en LEO satisfait à une règle de retrait en cinq ans par décroissance naturelle, et expliquer pourquoi la réponse dépend de l'activité solaire
5. Ordonner la passivation et l'arrêt d'un petit satellite pour que toutes les étapes sauf la dernière puissent être vérifiées
6. Préparer le rapport de retrait et les notifications de clôture, avec leurs échéances

---

## 19.1 Traiter une urgence

### 19.1.1 Ce qui change

Le chapitre 17, §17.4, donne le critère : si rien de plus n'est fait pendant ce passage, le satellite sera-t-il encore en sécurité au suivant ? Quand la réponse est non, quatre choses changent à la fois.

- **L'autorité.** Le directeur de vol (DV) prend la conduite directe. Chaque étape de la fiche d'urgence continue de nommer qui l'exécute, mais le tour de table GO/NO-GO est remplacé par l'ordre du DV, consigné avec sa raison (chapitre 4, §4.4.5). Sur EOSAT-1, le DV est le seul poste autorisé à commander directement le mode survie d'urgence.
- **Les effectifs.** L'équipe d'urgence est rappelée : les consoles des sous-systèmes touchés, leurs ingénieurs d'appui, l'ingénieur du segment sol. Le DV peut affecter une personne uniquement à la tenue du journal et de la chronologie, car personne à une console n'aura le temps de le faire.
- **Les moyens sol.** Toutes les stations qui peuvent voir le satellite sont demandées, y compris les réseaux partenaires et bénévoles. Il peut falloir déplacer les réservations de routine d'autres utilisateurs ; les accords qui le permettent se concluent avant le lancement plutôt que pendant une urgence (chapitre 10).
- **La communication.** Le responsable de mission est informé sur-le-champ et se charge de toute la communication hors de la salle. Personne d'autre ne parle aux clients, aux partenaires ou à la presse.

Une urgence prend fin quand le satellite est stable, en bilan de puissance positif et commandable. Le DV rend la conduite aux responsables de console, l'annonce sur la boucle, et l'anomalie se poursuit comme contingence au niveau orange (chapitre 17, §17.4). La restitution est préparée avec le même soin que la prise de conduite, et la plupart des fiches d'urgence d'EOSAT-1 la font précéder d'une période de stabilisation de plusieurs orbites, car la première éclipse après une urgence fait encore partie de l'urgence.

### 19.1.2 Les six fiches d'urgence d'EOSAT-1

Le tableau 19.1 résume le jeu. Chaque fiche est reproduite sur double page au §19.2. Les responsables sont donnés par indicatif de console : EPS/TCS (Puissance et thermique), SYS (FDIR / Systèmes, la console de détection, isolation et reprise des pannes), TT&C (télémesure, poursuite et télécommande), DYN (la console d'attitude Dynamique du vol).

**Tableau 19.1** — Les fiches d'urgence d'EOSAT-1.

| Fiche | Titre | Resp. | Entrée quand | Première action | Fin quand |
|---|---|---|---|---|---|
| EMG-001 | Mode survie d'urgence | DV | Au moins deux des conditions suivantes : état de charge sous 15 % ; erreur d'attitude supérieure à 30° ; vitesse angulaire supérieure à 2°/s ; deux redémarrages ou plus en une heure ; température de batterie hors de 0 à 45 °C ; liaison non accrochée pendant plus d'un passage ; ou l'ordinateur déjà dans son mode d'urgence | Confirmer ou commander le mode d'urgence ; vérifier ce que le satellite a déjà délesté avant de délester quoi que ce soit | Une attente de stabilisation d'au moins trois orbites, puis un retour planifié |
| EMG-002 | Perte totale d'alimentation | EPS/TCS | État de charge sous 10 % | Délester jusqu'à la configuration de survie en moins de 60 s ; réchauffeur de batterie sous thermostat | Aucune charge restaurée tant que l'état de charge ne dépasse pas 30 % |
| EMG-003 | Redémarrage de l'OBC | SYS | Ordinateur qui ne répond plus ou dégradé, confirmé par deux indicateurs indépendants | Capturer l'état ; suspendre la charge utile ; envoyer le redémarrage commandé | Application en cours d'exécution ; télémesure de servitude réactivée ; sous-systèmes en communication |
| EMG-004 | Perte de communication | TT&C | Aucune télémesure pendant deux fenêtres de passage consécutives ou plus | Vérifier le sol ; essayer toutes les stations ; commandes à l'aveugle sur les deux transpondeurs | Contact rétabli ; ou, au bout de 48 h, une campagne étendue comprenant au moins 30 jours d'écoute passive |
| EMG-005 | Perte d'attitude | DYN | Vitesse angulaire supérieure à 2°/s sur un axe quelconque | Délester ; commander l'amortissement des vitesses angulaires par les magnétocoupleurs | Vitesses amorties, pointage solaire rétabli, bilan de puissance positif |
| EMG-006 | Emballement thermique | EPS/TCS | Un réchauffeur bloqué allumé et une température de zone qui monte sans contrôle | Réchauffeur éteint par commande, puis par forçage de la consigne, puis par ouverture de sa ligne d'alimentation | Température en baisse ; cause évaluée |

*[Source : procedures/emergency/emergency_safe_mode.md (liste des déclencheurs ; attente de trois orbites), total_power_failure.md (SoC sous 10 % ; 60 s ; seuil de 30 %), obc_reboot.md, loss_of_communication.md (deux fenêtres de passage ; points de décision à 12, 24 et 48 h ; écoute de 30 jours), loss_of_attitude.md (2°/s), thermal_runaway.md ; procedure_index.yaml]*

**EMG-001 est la fiche maîtresse.** On y entre sur une combinaison d'indicateurs, parce qu'une urgence se présente généralement comme plusieurs choses qui tournent mal en même temps. Elle renvoie l'opérateur vers les fiches spécialisées de puissance, de communication et d'attitude à mesure que chaque problème est isolé.

**EMG-004 dure des jours.** La perte de communication est la seule urgence que l'équipe ne peut pas traiter en un seul passage. La fiche comporte des points de décision à 12, 24 et 48 heures après le dernier contact. Le point des 24 heures correspond à la minuterie de perte de commande du satellite lui-même : au bout de 24 heures sans télécommande acceptée, EOSAT-1 bascule sur son autre transpondeur, puis de nouveau toutes les 24 heures ; le sol concentre donc ses commandes à l'aveugle et son écoute sur les passages qui suivent chaque basculement. Au-delà de 48 heures, la fiche devient une campagne étendue, avec poursuite radar lorsqu'elle est disponible et écoute passive pendant au moins 30 jours. STEREO-B, récupéré après près de deux ans de silence, montre pourquoi la campagne vaut d'être menée (chapitre 17, §17.9.3).

**EMG-006 va de l'action la plus douce à la plus brutale.** Un réchauffeur qui refuse de s'éteindre par commande est d'abord neutralisé par modification de sa consigne, et seulement ensuite isolé par ouverture de sa ligne d'alimentation. Cet ordre suit le principe de l'action réversible (chapitre 17, §17.7.2).

*[Source : subsystems/ttc.yaml cmd_loss_switch_timeout_s (24 h) ; procedures/emergency/loss_of_communication.md]*

---

## 19.2 Les fiches d'urgence

Les six fiches suivent dans l'ordre numérique. Chacune est une double page : le briefing sur la page de gauche, les étapes sur la page de droite.

{{card EMG-001}}

{{card EMG-002}}

{{card EMG-003}}

{{card EMG-004}}

{{card EMG-005}}

{{card EMG-006}}

---

## 19.3 Fin de vie : la décision

Une mission se termine par une décision. Cette décision peut être planifiée, à la fin de la durée de vie de conception ; forcée, par une défaillance qui rend la suite de la mission indigne de son coût ; ou prudente, quand les ergols ou la batterie atteignent la réserve nécessaire pour retirer le satellite en sécurité. L'autorité canadienne de réglementation du spectre, Innovation, Sciences et Développement économique Canada (ISDE), définit la fin de la vie opérationnelle comme le moment où un satellite a achevé sa mission, épuisé son carburant, ou subi une anomalie irrécupérable ou une défaillance catastrophique. Chacun de ces déclencheurs fait démarrer le compte à rebours du retrait.

*[Source : ISDE, SMSE-009-26, paragraphe 99 (définition de la fin de la vie opérationnelle)]*

Pour EOSAT-1, le déclencheur prudent est explicite. Le budget de propulsion garde en réserve, à partir du milieu de la mission, au moins 40 m/s d'incrément de vitesse, de quoi assurer les 35,6 m/s des arcs de retrait plus une marge de dispersion de 10 %, ainsi que 170 h de durée de poussée et 500 allumages, et cette réserve n'est pas disponible pour la compensation de traînée. Quand l'incrément de vitesse, la durée de poussée ou les allumages restants approchent de la réserve, la mission est à son terme, quel que soit l'état de la charge utile.

*[Source : subsystems/prop.yaml (notes sur le budget d'incrément de vitesse ; politique de réserve) ; conditions préalables de NOM-014]*

La décision est prise lors de la revue de fin de vie (chapitre 12, §12.3), qui pose deux questions : la mission utile est-elle terminée, et les procédures de retrait sont-elles prêtes ? La revue examine les ergols restants et la santé de la batterie, le plan de retrait, la dernière orbite et sa décroissance prévue, ainsi que l'état de chaque fiche de la chaîne de fin de vie. L'ISO 24113 ajoute une troisième question pour toute proposition de prolonger plutôt la mission : la capacité de retrait doit être réévaluée avant que la prolongation soit approuvée. Un satellite qui continue de voler au-delà de sa fin prévue entame les ergols et la santé de batterie dont le retrait a besoin, et une prolongation de mission est la façon la plus courante dont un plan de retrait conforme devient non conforme.

*[Source : ISO 24113:2023, Foreword (modifications de la quatrième édition : réévaluation de la capacité de retrait avant prolongation de mission)]*

---

## 19.4 Ce que demandent les règles, au niveau de l'exploitation

Cette section résume, pour l'équipe d'exploitation, ce qu'un satellite comme EOSAT-1 devrait faire en fin de vie s'il était sous licence au Canada. EOSAT-1 est un satellite d'enseignement ; les obligations sont celles d'instruments publics canadiens et internationaux, vérifiées en novembre 2026. Un véritable opérateur travaille à partir des conditions de ses propres licences, qui font foi.

### 19.4.1 Deux licences canadiennes

Un satellite canadien d'observation de la Terre détient au moins deux autorisations qui concernent la fin de vie.

**La licence de spectre (ISDE).** La décision SMSE-009-26 d'ISDE, d'avril 2026, a modifié les conditions relatives aux débris spatiaux des licences de station spatiale. Sa décision D10 dispose : « Tous les titulaires canadiens de licences de satellites non géostationnaires en orbite LEO seront obligés d'éliminer les satellites en question par une rentrée dans l'atmosphère terrestre aussi rapidement que possible, mais dans un délai maximal de cinq ans, après la fin de leur vie utile. » La décision D11 exige des demandeurs qu'ils démontrent une probabilité de retrait réussi d'au moins 90 % pour chaque satellite. Les décisions D4 et D5 exigent de chaque titulaire qu'il s'inscrive auprès d'un service de surveillance de l'espace (SSA) pendant la vie opérationnelle du satellite et qu'il tienne à jour ses données d'orbite et ses contacts. ISDE applique les conditions mises à jour aux licences existantes et nouvelles, mais les limite aux satellites lancés deux ans après la publication de la décision (décision D19), c'est-à-dire aux satellites lancés à partir d'avril 2028 environ. Les conditions normalisées de licence ajoutent alors deux obligations de compte rendu : aviser ISDE au moins six mois avant la mise hors service ou la désorbitation d'un satellite, et présenter un rapport final sur les mesures de réduction des débris prises au plus tard 60 jours civils après la mise hors service ; et aviser ISDE du retrait du satellite de l'orbite.

*[Source : ISDE, SMSE-009-26, décisions D4, D5, D10, D11, D19 et annexe ; ISDE, N2 – Space Station Licences (conditions de licence), sections 15 et 19.3]*

**La licence de télédétection.** Un satellite d'observation de la Terre exploité depuis le Canada a aussi besoin d'une licence au titre de la Loi sur les systèmes de télédétection spatiale. Son règlement exige que la demande décrive la méthode de retrait de chaque satellite et sa fiabilité (annexe 1, article 12) ; fait une condition de la licence que l'opérateur évalue régulièrement le plan de retrait du système et demande une modification lorsque ce plan doit changer ; exige que l'opérateur avise le ministre par écrit, sans délai, de toute décision de cesser l'exploitation ; et exige un rapport dans les 21 jours si un satellite devient inopérant.

*[Source : Remote Sensing Space Systems Regulations (SOR/2007-66), articles 12(d), 12(f) et 23(2), et annexe 1, article 12]*

Deux points demandent de la prudence. La condition de licence (section 15) dispose que les satellites non géostationnaires en orbite terrestre basse « doivent procéder à une rentrée contrôlée dès que possible », dans un délai de cinq ans, alors que la décision D10 elle-même parle d'élimination par une rentrée dans l'atmosphère (« de-orbit » dans la version anglaise) ; un engin comme EOSAT-1, doté d'un petit propulseur et incapable de cibler sa rentrée, peut abaisser son orbite mais ne peut pas maîtriser l'endroit où il rentre. Un véritable opérateur confirmerait auprès d'ISDE quelle lecture s'applique à sa licence, et si son satellite, compte tenu de sa date de lancement, relève même des conditions mises à jour. Par ailleurs, la limite de cinq ans est bien plus courte que le plafond de 25 ans des lignes directrices internationales ci-dessous ; c'est la limite par rapport à laquelle EOSAT-1 est planifié.

### 19.4.2 Lignes directrices et normes internationales

**Lignes directrices de l'IADC.** Les lignes directrices du Comité de coordination inter-agences sur les débris spatiaux, dans leur révision de 2025, demandent que les objets traversant la région protégée LEO soient désorbités, par rentrée directe si possible, ou à défaut laissés sur une orbite dont la durée de vie résiduelle est aussi courte que possible et ne dépasse pas 25 ans, avec une probabilité de réussite d'au moins 90 % et un objectif de 99 %. Elles décrivent la passivation comme l'élimination de l'énergie stockée pour réduire le risque de fragmentation, et elles en détaillent la signification pour un engin spatial : épuiser aussi complètement que possible les ergols et le gaz de pressurisation résiduels, par des poussées ou par mise à l'air libre ; vider les réservoirs à haute pression ; concevoir les batteries contre la fragmentation et désactiver leurs lignes de charge à la fin des opérations ; et couper l'alimentation des roues à inertie pendant la phase de retrait.

*[Source : IADC, IADC-02-01 Rev. 4 (16 janvier 2025), sections 3.4.1, 5.2.1 et 5.3.2]*

**ISO 24113.** La norme internationale fixe les exigences primaires de réduction des débris pour les systèmes non habités dans l'espace proche de la Terre. Au niveau de l'exploitation, elle demande trois choses. Passiver : épuiser, désactiver ou mettre en sécurité de façon permanente toute réserve d'énergie susceptible de provoquer une fragmentation accidentelle, de préférence dès qu'elle n'est plus nécessaire, jusqu'à ce que ce qui reste ne puisse raisonnablement en provoquer une. Retirer : quitter les régions protégées, avec une probabilité de réussite déclarée ; les notes de la norme soulignent l'intérêt de durées de vie résiduelles bien inférieures à 25 ans en LEO. Et planifier : le plan de réduction des débris établi lors de la conception est la référence que l'équipe d'exploitation exécute et au regard de laquelle elle rend compte.

*[Source : ISO 24113:2023, définitions 3.19 (passivate) et 3.20 (probability of successful disposal), clauses 7.2.2, 7.3.3 et 8.2, Foreword]*

**Règlement des radiocommunications.** Le Règlement des radiocommunications de l'Union internationale des télécommunications exige que les stations spatiales soient équipées de dispositifs permettant de faire cesser immédiatement leurs émissions par télécommande lorsque cela est nécessaire. L'Union internationale des radioamateurs, qui coordonne les fréquences du service d'amateur par satellite dans lesquelles se trouve la balise en ultra-haute fréquence (UHF) d'EOSAT-1, ajoute qu'un émetteur ne devrait pas être réactivé par une remise sous tension ; le remettre en marche devrait exiger une commande positive du sol.

*[Source : IARU, *Controlling Space Station Transmitters*, Rev. 27 (27 août 2010), citant le numéro 22.1 du Règlement des radiocommunications]*

**Immatriculation.** La Convention sur l'immatriculation demande à l'État d'immatriculation d'informer le Secrétaire général des Nations unies, aussi complètement et aussi rapidement que possible, des objets qu'il a immatriculés et qui ne sont plus en orbite terrestre. Le rôle de l'opérateur est de communiquer la date au registre national.

*[Source : Convention sur l'immatriculation des objets lancés dans l'espace extra-atmosphérique, article IV(3)]*

### 19.4.3 De l'obligation à la fiche

Le tableau 19.2 traduit les obligations en actions d'exploitation.

**Tableau 19.2** — Obligations de fin de vie d'un satellite LEO d'observation de la Terre sous licence canadienne, et fiche d'EOSAT-1 qui porte chacune d'elles.

| Obligation | Source | Quand | Action d'exploitation | Fiche |
|---|---|---|---|---|
| Avis de mise hors service ou de désorbitation | Conditions de licence d'ISDE, §19.3 | Au moins 6 mois avant | Avis envoyé ; plan de retrait confirmé lors de la revue de fin de vie | Condition préalable d'EOL-001 |
| Avis de décision de cesser l'exploitation | Règlement sur les systèmes de télédétection spatiale, art. 12(f) | Sans délai après la décision | Avis envoyé par l'opérateur | Condition préalable d'EOL-001 ; EOL-003, étape 5 |
| Désorbitation (D10) ou rentrée contrôlée (licence, §15) dans les cinq ans suivant la fin de la vie opérationnelle ; satellites lancés à partir d'avril 2028 environ (D19) | ISDE SMSE-009-26 D10, D19 ; conditions de licence, §15 | À partir de la fin de la vie opérationnelle | Poussées de retrait ; durée de vie résiduelle inférieure à cinq ans au minimum solaire | NOM-014 |
| Passivation de l'énergie stockée | IADC 5.2.1 ; ISO 24113 | Pendant le retrait, dès que chaque réserve n'est plus nécessaire | Propulsion en sécurité et inhibée (iode solide laissé non chauffé), autonomie désactivée, roues arrêtées, chemin de charge de la batterie ouvert | NOM-014, EOL-001 |
| Cessation des émissions | Règlement des radiocommunications, n° 22.1 | Fin de la mission | Tous les émetteurs éteints, vérifiés autant que possible | EOL-002 |
| Rapport final de réduction des débris | Conditions de licence d'ISDE, §19.3 | Dans les 60 jours suivant la mise hors service | Rapport déposé | EOL-003, étape 4 |
| Fournisseur de surveillance de l'espace tenu informé | ISDE SMSE-009-26 D4–D5 | Vie opérationnelle ; fin des opérations | Fournisseur informé de la fin des opérations | EOL-003, étape 3 |
| Rapport sur un satellite inopérant | Règlement sur les systèmes de télédétection spatiale, art. 23(2) | Dans les 21 jours, si le satellite tombe en panne à la place | Le rapport d'anomalie devient un rapport réglementaire | Chapitre 17 ; EOL-003 adaptée |
| Avis de retrait de l'orbite | Conditions de licence d'ISDE, §15 ; Convention sur l'immatriculation, art. IV(3) | Après la rentrée | ISDE avisé ; date communiquée au registre | EOL-003, étape 7 |

<!-- FIG: Horizontal timeline, not to scale. Markers: "End-of-life review" (T−6 months: notice to ISED; disposal plan confirmed); "Decision to discontinue" (notice to the remote-sensing authority without delay); "End of operational life" (start of the 5-year de-orbit window, drawn as a bracket extending right); "NOM-014 burns" (weeks); "EOL-001 passivation" and "EOL-002 last emission = decommissioning" (one or two passes); "Final report ≤ 60 days" bracket; "Re-entry" (years later; predicted 1.5 years at mean activity, 4.2 years at solar minimum, from §19.5) with "removal notice to ISED; registry date". A separate branch below the main line: "Satellite fails instead → report within 21 days". Sources: Table 19.2; §19.5. House style. -->

![Figure 19.1](figures/out/fig_b2_19_1_eol_timeline.png)

**Figure 19.1** — La chronologie de fin de vie d'un satellite LEO sous licence canadienne, de la revue de fin de vie à l'avis de retrait après la rentrée.

---

## 19.5 La capacité de retrait d'EOSAT-1

### 19.5.1 La décroissance naturelle ne suffit pas

Sans propulsion, un engin spatial en LEO quitte l'orbite sous l'effet de la seule traînée atmosphérique, et la vitesse de ce processus dépend de son altitude, de son coefficient balistique et surtout de la densité de la haute atmosphère, qui monte et descend avec l'activité solaire. La configuration d'EOSAT-1 consigne la méthode utilisée pour estimer sa décroissance : l'équation de décroissance d'une orbite circulaire intégrée jusqu'à 120 km, avec un coefficient balistique de 77,9 kg/m², l'atmosphère exponentielle CIRA-72 tabulée dans *Fundamentals of Astrodynamics and Applications* de Vallado pour une activité solaire moyenne, et 0,35 fois cette densité pour le minimum solaire. Depuis l'altitude moyenne de 513 km, la méthode donne environ 5,0 ans à activité solaire moyenne et environ 14,2 ans au minimum solaire. Une nouvelle intégration avec les mêmes entrées reproduit les deux valeurs à 0,1 an près.

*[Source : subsystems/prop.yaml (méthode de décroissance, coefficient balistique, résultats) ; journal des valeurs (Orbit : altitude géodésique moyenne 513 km). Reproduction par l'agent D5 avec la même méthode et la même table : 4,95 et 14,15 ans.]*

La configuration consigne aussi une vérification croisée avec un modèle d'atmosphère moderne, NRLMSIS 2.1, utilisant une densité moyenne globale : un indice de flux solaire F10.7 maintenu à 140 donne 4,7 ans, proche de la valeur à activité moyenne, tandis qu'un flux de 70 maintenu constant pendant toute la décroissance donne 33 ans. Ce dernier nombre est une borne supérieure, puisqu'aucun minimum solaire ne dure des décennies, mais l'écart montre qu'**une prévision de durée de vie ne vaut que par l'hypothèse d'activité solaire qui la sous-tend**. Un plan de retrait qui ne respecte une limite qu'à activité moyenne ne la respecte pas.

Avec 14 ans au minimum solaire, la décroissance naturelle depuis 513 km ne respecte pas la limite de cinq ans d'ISDE, si bien qu'EOSAT-1 doit abaisser son orbite.

### 19.5.2 Les arcs de retrait

La conception du retrait d'EOSAT-1 abaisse le périgée de 513 km à 390 km par des arcs rétrogrades de son propulseur à iode, chacun centré sur l'apogée et déplacé avec lui à mesure que l'aplatissement terrestre fait tourner la ligne des apsides (tableau 19.3).

**Tableau 19.3** — La conception du retrait d'EOSAT-1.

| Grandeur | Valeur | Source |
|---|---|---|
| Orbite de retrait | Apogée d'environ 513 km, périgée de 390 km | subsystems/prop.yaml |
| Incrément de vitesse | 34,3 m/s en impulsionnel, rétrograde ; 35,6 m/s en arcs de 20 minutes (rendement d'arc 0,964) | Dérivé : vitesse circulaire à 513 km moins vitesse à l'apogée de l'orbite 513 × 390 km, reproduit par D5 ; perte d'arc d'après subsystems/prop.yaml |
| Arcs | Environ 460 de 0,078 m/s, un par orbite, sur environ 30 jours ; chacun d'environ 20 min dans un chien de garde de poussée de 1800 s | NOM-014 ; subsystems/prop.yaml |
| Périgée pendant la campagne | 513 → environ 470 après 10 jours, 430 après 20 → 390 km | NOM-014 (plan d'arcs, étape 1) |
| Durée de vie résiduelle | Environ 1,5 an à activité moyenne ; environ 4,2 ans au minimum solaire | subsystems/prop.yaml (même méthode qu'au §19.5.1) |
| Sensibilité | Environ 3,6 km de périgée par m/s d'incrément de vitesse rétrograde | Dérivé : 123 km / 34,3 m/s |
| Réserve gardée à partir du milieu de la mission | Au moins 40 m/s (retrait plus 10 %), 170 h de durée de poussée et 500 allumages | subsystems/prop.yaml ; NOM-014 |
| Capacité totale en début de vie | Environ 354 m/s idéaux sur la pleine charge d'iode | journal des valeurs (Mass and propulsion) |

Quatre conséquences opérationnelles en découlent.

- **La marge est d'environ 16 %, au minimum solaire.** Une durée de vie résiduelle de 4,2 ans est inférieure de 16 % à la limite de cinq ans, ce qui laisse peu de latitude. La configuration note que 5,0 ans au minimum solaire exigeraient un périgée de 405 km, soit 30,1 m/s ; le plan ajoute de la marge en descendant plus bas.
- **L'incertitude du modèle est plus grande que la marge.** Avec le flux NRLMSIS maintenu à 70, la durée de vie résiduelle depuis un périgée de 390 km est de 7,2 ans. Un périgée de 360 km respecterait cinq ans même sous cette borne et tient dans le budget d'iode (44,4 m/s en arcs, environ 113 arcs et 7,5 jours de plus), mais la configuration garde 390 km. Le rapport de retrait doit donc indiquer la méthode et l'hypothèse d'activité solaire, et EOL-003 demande à la dynamique du vol de fournir à la fois la valeur moyenne et la valeur au minimum solaire.
- **Chaque arc est une manœuvre.** Chacun des quelque 460 arcs est armé, exécuté et vérifié comme toute manœuvre d'orbite, avec les mêmes verrouillages, les mêmes critères d'abandon et la même commande en deux temps (chapitre 6, §6.8.4 ; chapitre 9) ; le sol charge les arcs de chaque jour en séquences datées et les contrôle une fois par jour. Un arc abandonné laisse son incrément de vitesse partiel dans l'orbite, et la dynamique du vol replanifie le reste à partir de la nouvelle orbite.
- **Si la propulsion tombe en panne, l'équipe passive quand même.** Un satellite qui ne peut pas abaisser son orbite décroît naturellement en environ 5 ans à activité moyenne et 14 ans au minimum solaire. L'équipe met la propulsion en sécurité (NOM-014, étape 7), passive le satellite avec les fiches du §19.9 et signale la non-conformité ; une anomalie de propulsion en fin de mission (CTG-028) est donc aussi une question de retrait.

*[Source : subsystems/prop.yaml ; procedures/nominal/eol_disposal.md (NOM-014), écarts ; fiche NOM-014]*

<!-- FIG: Two panels. Left: perigee altitude over the about 30-day arc campaign, 513 → about 470 → 430 → 390 km, with the apogee held at about 513 km as a horizontal dashed line. Right: residual lifetime (years, log scale) for three cases — natural decay from 513 km and the 513 × 390 km disposal orbit — each shown at mean solar activity and at solar minimum (5.0 and 14.2 years; 1.5 and 4.2 years), with the five-year ISED limit as a horizontal red line and the 25-year IADC ceiling as a grey line; an error whisker on the disposal-orbit bar reaching 7.2 years labelled "sustained F10.7 = 70 (upper bound)". Data: Table 19.3; subsystems/prop.yaml. House style. -->

![Figure 19.2](figures/out/fig_b2_19_2_disposal.png)

**Figure 19.2** — Le retrait d'EOSAT-1 : le périgée pendant la campagne d'arcs, et la durée de vie résiduelle avant et après le retrait par rapport aux limites de cinq ans et de 25 ans.

---

## 19.6 Passivation

La passivation élimine toute réserve d'énergie susceptible de faire éclater le satellite une fois que l'équipe a cessé de le surveiller. Sur un petit satellite, la liste est courte, mais chaque élément a sa propre action, sa propre vérification et, souvent, un résidu qui ne peut pas être éliminé. Le tableau 19.4 donne la liste d'EOSAT-1.

**Tableau 19.4** — Les réserves d'énergie d'EOSAT-1 en fin de vie, la manière dont chacune est mise en sécurité, et ce qui reste.

| Réserve | Action | Fiche et étape | Vérifiée par | Résidu |
|---|---|---|---|---|
| Ergols | Laissés à bord sous forme d'iode solide dans le réservoir non chauffé ; les expulser demanderait plus de 1000 h de poussée | NOM-014, étape 6 | Masse d'iode consignée | Environ 300 g d'iode solide, sans pression ni énergie stockée |
| Armement de la propulsion | Désarmée ; réchauffeur du réservoir éteint ; inhibition sol verrouillée ; ligne de propulsion coupée, si bien que le réservoir ne peut plus être chauffé | NOM-014, étape 7 | État de la propulsion sûr ; indicateur d'inhibition positionné ; ligne coupée | Aucun |
| Automatisation de bord | Plan bord désactivé et vidé ; procédures de bord arrêtées | EOL-001, étape 1 | Rapports d'état du plan bord et des procédures | Aucun |
| Autonomie de bord | Surveillance bord désactivée ; les deux règles événement-action qui agissent sur la radio désactivées | EOL-001, étape 2 | Rapport des définitions événement-action | Restent les règles déclenchées par événement qui ne font qu'éteindre ou désarmer |
| Roues de réaction | Gestion automatique du moment cinétique arrêtée ; toutes les roues ralenties jusqu'à l'arrêt ; contrôle d'attitude et sa ligne d'alimentation coupés | EOL-001, étape 4 | Moment cinétique total proche de zéro ; ligne coupée | Aucun ; le satellite n'est plus contrôlé |
| Batterie | Régulateur de charge éteint, de sorte que les générateurs solaires ne peuvent plus la charger ; elle se décharge dans les charges restantes | EOL-001, étape 5 | Courant de charge nul au soleil ; état de charge en baisse | La batterie ne peut pas être déconnectée ; elle finit déchargée mais toujours connectée |
| Émetteurs | Amplificateur et émetteur bande S éteints, puis la balise UHF | EOL-002, étapes 2–4 | Perte de la porteuse ; rapport de balise ; puis perte de la balise | Le récepteur et l'ordinateur restent alimentés jusqu'à épuisement de la batterie |

*[Source : fiches NOM-014, étapes 6–7 (procedures/nominal/eol_disposal.md, étapes 8–9) ; commands/tc_catalog.yaml ; subsystems/ttc.yaml (balise sur la ligne non commutable du récepteur) ; fiches EOL-001, EOL-002]*

Deux éléments du tableau méritent un examen plus attentif.

**L'autonomie avant les charges.** Une charge coupée depuis le sol ne reste coupée que si rien à bord ne la rallume. EOSAT-1 a trois éléments qui le pourraient : un plan bord daté, une procédure de contrôle bord encore en cours d'exécution et des règles événement-action. Deux de ces règles comptent particulièrement : l'une augmente la puissance de l'émetteur quand l'accrochage de la liaison montante tombe puis revient ; l'autre bascule sur l'autre transpondeur toutes les 24 heures sans télécommande acceptée, ce qui, après la dernière commande de la mission, est exactement l'état dans lequel se trouvera le satellite. EOL-001 désactive donc d'abord l'automatisation et ces règles, et coupe l'ensemble du service de surveillance bord, ce qui désarme aussi toutes les règles déclenchées par une surveillance, avant de toucher à la moindre charge. Le §19.9 montre comment elle fait suite aux poussées de retrait.

**La batterie est le résidu qui compte.** Ni les lignes directrices de l'IADC ni l'ISO 24113 ne peuvent faire disparaître une batterie dépourvue d'interrupteur de déconnexion. Ce qu'EOSAT-1 peut faire, c'est ce que demandent les lignes directrices de l'IADC : désactiver la ligne de charge, pour que la batterie se décharge et reste déchargée. Les générateurs solaires ne pouvant plus la recharger, les charges restantes (l'ordinateur à 6 W, le récepteur à 1,5 W, l'émetteur lorsqu'il est en émission, et les réchauffeurs de la batterie et de l'ordinateur lorsque leurs thermostats l'exigent) la vident en quelques heures. La question de savoir si la batterie aurait dû avoir un interrupteur de déconnexion relève de la conception du satellite suivant plutôt que de l'exploitation ; *Conception concourante d'engins spatiaux*, chapitre 3, §3.6, la soulève dès la conception.

*[Source : monitoring/s19_rules.yaml (règles de coupure de la liaison montante et de perte de commande) ; journal des valeurs (Unit powers : OBC 6 W, récepteur bande S 1,5 W, émetteur bande S 5 W, réchauffeur de batterie 8 W, réchauffeur de l'OBC 4 W) ; IADC-02-01 Rev. 4 §5.2.1(2)]*

---

## 19.7 Mettre fin aux émissions

Les dernières commandes d'une mission éteignent ses émetteurs, et leur ordre découle de ce qui peut encore être vérifié et de ce qui ne doit plus être envoyé ensuite.

**Vérifier chaque étape qui peut l'être.** EOSAT-1 dispose de deux liaisons descendantes indépendantes : la chaîne bande S et la balise UHF. Le rapport de la balise, toutes les 30 secondes, porte l'état de l'amplificateur de puissance bande S et la charge de la batterie. EOL-002 éteint donc d'abord la bande S : l'amplificateur de puissance, puis l'émetteur lui-même comme seconde inhibition indépendante. La station voit disparaître la porteuse bande S, et le rapport de balise suivant confirme que l'amplificateur est éteint. Ce n'est qu'ensuite que la balise est éteinte, par la dernière commande. Sa vérification est l'absence du paquet de balise suivant, et après cela plus rien ne peut être vérifié.

**Ne rien envoyer ensuite.** Le récepteur et l'ordinateur restent alimentés jusqu'à épuisement de la batterie ; une commande parasite pourrait donc encore être acceptée. Sur EOSAT-1, toute télécommande acceptée met sous tension la ligne de l'émetteur bande S pour 300 s ; l'amplificateur de puissance étant éteint, la liaison descendante ne peut pas rayonner, mais la règle selon laquelle rien n'est envoyé après la dernière commande protège le silence que l'équipe vient de vérifier. Le DV et le responsable de mission conviennent de cette règle avant le passage, et elle est inscrite dans la fiche.

*[Source : simulation.yaml ttc.auto_tx_hold_s (300 s) ; telemetry/hk_structures.yaml (contenu du rapport de balise, 30 s) ; commands/tc_catalog.yaml (TTC_PA_OFF, EPS_TRANSPONDER_TX, TTC_BEACON_TX_OFF)]*

Après la dernière commande, l'équipe écoute sur les deux bandes lors des deux passages programmés suivants et n'envoie rien. Si une porteuse est entendue, l'équipe n'envoie toujours rien : le DV et le responsable de mission décident de la suite, et la réception est consignée dans le rapport de retrait. Un satellite dont les générateurs solaires peuvent encore alimenter le bus peut se réveiller au retour du Soleil ; la recommandation de l'IARU selon laquelle un émetteur ne doit pas être réactivé par une remise sous tension existe précisément pour ce cas, et c'est une exigence de conception, que l'équipe d'exploitation peut seulement vérifier.

La balise relève de la console FDIR / Systèmes plutôt que de la console TT&C, car c'est la dernière liaison descendante indépendante du satellite et l'éteindre est une décision de survie de la plateforme (chapitre 4, §4.3.1). EOL-002 conserve cette répartition : la console TT&C est responsable de la fiche, et la console FDIR / Systèmes envoie la dernière commande.

---

## 19.8 Rapports et clôture

Quand le satellite est silencieux, le travail n'est pas fini. EOL-003, une fiche exclusivement sol, porte les rapports et la clôture.

- **L'enregistrement.** Le DV consigne la date de mise hors service et l'heure de la dernière émission, qui font démarrer le délai de 60 jours du rapport final à ISDE.
- **L'orbite finale.** La dynamique du vol ajuste la dernière orbite et prévoit la durée de vie résiduelle à activité moyenne et au minimum solaire, en indiquant la méthode (§19.5).
- **Les notifications.** Le fournisseur de surveillance de l'espace est informé que les opérations ont pris fin et que le satellite ne peut plus manœuvrer. ISDE reçoit le rapport final de réduction des débris dans les 60 jours civils : les manœuvres de retrait, l'iode restant à bord, l'état de passivation de la batterie, des roues et du réservoir d'iode, la fin des émissions, la rentrée prévue et tout risque résiduel. L'autorité de télédétection détient déjà l'avis de cessation d'exploitation ; l'équipe le confirme.
- **L'archive.** La télémesure, le journal d'exploitation, les fiches avec leurs annotations, les dossiers d'anomalie et le rapport de retrait rejoignent l'archive de la mission, avec un responsable nommément désigné. Le chapitre 11, §11.7, explique pourquoi les enseignements de cette archive sont rédigés pour l'équipe suivante.
- **La longue traîne.** La rentrée a lieu des années plus tard, après que l'équipe est passée à autre chose. La fiche nomme un responsable qui revoit la prévision de décroissance au moins une fois par an et qui, après la rentrée, avise ISDE du retrait et communique la date au registre national pour le registre des Nations unies.

La longue traîne est la partie la plus souvent oubliée. Une revue de clôture de mission (chapitre 12, §12.3) qui ferme l'archive sans nommer qui enverra l'avis de retrait dans quatre ans n'a pas clos la mission.

---

## 19.9 Les fiches de fin de vie

La fin de vie d'EOSAT-1 est exécutée avec quatre fiches, reproduites ci-dessous dans l'ordre de vol.

- **NOM-014, Poussées de retrait en fin de vie**, est la procédure de retrait du simulateur. C'est une fiche nominale, car elle est planifiée dès le premier jour de la mission, et elle est reproduite ici plutôt qu'avec les fiches de routine du chapitre 16 parce qu'elle ouvre la chaîne de fin de vie. Elle contrôle la propulsion et confirme le chien de garde de poussée de 1800 s, chauffe le réservoir d'iode avant chaque arc, exécute les quelque 460 arcs rétrogrades du tableau 19.3 depuis un maintien inertiel sur environ 30 jours, confirme l'orbite de retrait à partir d'une orbite de données GPS, consigne l'iode restant à bord, et se termine par la mise en sécurité de la propulsion : désarmée, réchauffeur éteint, inhibition sol verrouillée et ligne coupée. Sa fiche suivante est EOL-001. Sa condition préalable, au moins 40 m/s d'incrément de vitesse avec 170 h de durée de poussée, est la réserve que la fiche de planification de manœuvre protège pendant toute la mission (chapitre 16, §16.4.4).
- **EOL-001, Passivation de l'autonomie de bord et de l'énergie stockée**, fait suite à la mise en sécurité de la propulsion. Elle désactive l'automatisation de bord et les règles événement-action radio avant de toucher à la moindre charge (§19.6), puis coupe les lignes de la charge utile et du refroidisseur, arrête les roues, coupe le contrôle d'attitude et sa ligne d'alimentation, et ouvre le chemin de charge de la batterie. Sa dernière étape fait démarrer un compte à rebours : EOL-002 suit pendant le même passage ou le suivant.
- **EOL-002, Arrêt définitif des émetteurs**, met fin aux émissions dans l'ordre vérifiable du §19.7 et se termine par deux passages d'écoute.
- **EOL-003, Rapports de retrait et clôture**, est la fiche exclusivement sol du §19.8.

La séparation entre NOM-014 et les fiches EOL suit la nature du travail. Les poussées sont exécutées par la propulsion et la dynamique du vol sur un jour ou plus et exigent un propulseur en état de marche ; la passivation et l'arrêt sont un travail de plateforme fait en un ou deux passages, et ils doivent avoir lieu même quand aucune poussée n'est possible. Un satellite dont la propulsion est en panne saute donc les poussées, met en sécurité ce qu'il peut de la propulsion et passe directement à EOL-001.

<!-- FIG: Card chain for end of life, left to right: NOM-014 (Steps 1–7: watchdog, warm-up, about 460 arcs, disposal orbit confirmed, iodine recorded, propulsion safed) → EOL-001 (autonomy off, loads off, wheels stopped, charge path open) → EOL-002 (S-band off, beacon off, two listening passes) → EOL-003 (reports, archive, tracking to re-entry). A dashed bypass arrow from "Propulsion unusable (CTG-028)" directly to EOL-001 labelled "natural decay; report non-compliance". Under each card: lead console and duration (NOM-014 PROP, about 30 days; EOL-001 SYS, 1–2 passes; EOL-002 TT&C, 1 pass + 2 listening; EOL-003 FD, 60 days + until re-entry). House style. -->

![Figure 19.3](figures/out/fig_b2_19_3_eol_chain.png)

**Figure 19.3** — La chaîne de fiches de fin de vie, avec la dérivation utilisée quand le satellite ne peut plus abaisser son orbite.

*[Source : fiches NOM-014, EOL-001, EOL-002, EOL-003 (champs de fiche suivante)]*

{{card NOM-014}}

{{card EOL-001}}

{{card EOL-002}}

{{card EOL-003}}

---

## 19.10 Deux cas tirés de rapports publics

**ERS-2, 2011 : un retrait bien mené.** L'ESA a mis fin à l'exploitation de son satellite d'observation de la Terre ERS-2 le 5 septembre 2011, par une dernière commande à 13:16 GMT. En juillet et en août, les contrôleurs du centre d'opérations de l'ESA avaient effectué 66 manœuvres, abaissant l'altitude moyenne du satellite de 785 km à environ 573 km, où la traînée devait le faire rentrer en environ 15 ans, dans le respect de la ligne directrice des 25 ans alors en vigueur. À partir du 26 août, des allumages des propulseurs ont consommé presque tout le carburant restant. Les batteries ont été déconnectées, les émetteurs éteints, et les systèmes pressurisés vidés ou mis en sécurité.

**Pour l'exploitation :** le retrait a été une campagne de nombreuses petites manœuvres vérifiées plutôt qu'une seule grosse poussée ; et la passivation a couvert toutes les réserves d'énergie, dans un ordre qui se terminait par les émetteurs.

*[Source : ESA, « ERS satellite missions complete after 20 years », 12 septembre 2011]*

**Envisat, 2012 : un satellite mort avant son retrait.** L'ESA a perdu le contact avec son satellite d'observation de la Terre Envisat le 8 avril 2012, quelques semaines après son dixième anniversaire en orbite et au double de sa durée de vie prévue. Un mois de tentatives depuis un réseau de stations sol n'a donné aucune réponse, et l'ESA a déclaré la fin de la mission le 9 mai. Parmi les causes possibles, l'ESA a cité la perte d'un régulateur de puissance, ou un court-circuit ayant déclenché le mode survie suivi d'une seconde anomalie pendant la transition. Envisat avait été lancé vers 780 km et légèrement abaissé en 2010 pour conserver une réserve destinée à l'évitement de collision ; l'ESA avait expliqué que l'abaisser pour une rentrée en 25 ans n'avait jamais été envisageable, en raison de sa conception et de son carburant limité. Il reste en orbite, hors de contact.

**Pour l'exploitation :** une campagne de fin de vie ne peut être exécutée que par un satellite encore vivant. Chaque année d'exploitation prolongée est une année pendant laquelle une défaillance inattendue peut supprimer le retrait. Pour cette raison, l'ISO 24113 demande désormais de réévaluer la capacité de retrait avant de prolonger une mission (§19.3), et EOSAT-1 réserve ses ergols de retrait à partir du milieu de la mission.

*[Source : ESA, « ESA declares end of mission for Envisat », communiqué de presse 15-2012, 9 mai 2012 ; ESA, « Focus on space debris: Envisat », 11 octobre 2012]*

---

## Synthèse

| Thème | Point clé |
|---|---|
| Urgence | Attendre est un risque : conduite directe par le DV, équipe d'urgence rappelée, toutes les stations demandées, responsable de mission informé ; conduite restituée de façon délibérée une fois la situation stable |
| Fiches EMG | EMG-001, fiche maîtresse sur deux indicateurs ou plus ; EMG-002 puissance (SoC sous 10 %) ; EMG-003 redémarrage commandé ; EMG-004 perte de communication, points de décision à 12, 24 et 48 h, écoute de 30 jours ; EMG-005 culbutage au-delà de 2°/s ; EMG-006 emballement d'un réchauffeur |
| Décision de fin de vie | Mission achevée, carburant épuisé ou anomalie irrécupérable (définition d'ISDE) ; pour EOSAT-1, la réserve de 40 m/s, 170 h et 500 allumages ; réévaluer la capacité de retrait avant toute prolongation |
| Règles canadiennes | ISDE : désorbitation dans les cinq ans suivant la fin de la vie opérationnelle, probabilité de 90 %, avis 6 mois avant, rapport final dans les 60 jours, avis de retrait ; licence de télédétection : plan de retrait, avis de cessation, rapport de défaillance sous 21 jours |
| International | IADC Rev. 4 : plafond de 25 ans, liste de passivation ; ISO 24113 : passiver, retirer, planifier, réévaluer avant de prolonger ; Règlement des radiocommunications 22.1 : cessation par télécommande ; Convention sur l'immatriculation, art. IV(3) |
| Retrait d'EOSAT-1 | Décroissance naturelle de 5,0 ans (moyenne) et 14,2 ans (minimum solaire) depuis 513 km : non conforme. Environ 460 arcs sur 30 jours, 35,6 m/s (34,3 m/s en impulsionnel), périgée de 390 km : 1,5 et 4,2 ans. Écart de modèle jusqu'à 7,2 ans : indiquer l'hypothèse |
| Passivation | L'autonomie avant les charges ; propulsion en sécurité avec l'iode solide laissé non chauffé, roues arrêtées, chemin de charge de la batterie ouvert ; résidus déclarés |
| Émissions | La bande S d'abord, vérifiée par la balise ; la balise en dernier ; rien n'est envoyé ensuite ; deux passages d'écoute |
| Clôture | Rapport final sous 60 jours ; fournisseur SSA, autorités de licence et registre informés ; archive close ; un responsable suit jusqu'à la rentrée |
| Cas | ERS-2 : nombreuses manœuvres vérifiées, passivation complète ; Envisat : perdu avant son retrait |

---

## Exercices

1. **Urgence ou non.** À l'acquisition, la balise d'EOSAT-1 montre un état de charge de 12 %, l'ordinateur dans son logiciel applicatif et aucun redémarrage ; la bande S est muette. S'agit-il d'une urgence ? Dans quelle fiche entrez-vous, et quels indicateurs de la liste de déclencheurs d'EMG-001 sont remplis ?

2. **Restitution.** Rédigez les annonces du DV sur la boucle pour rendre la conduite aux responsables de console à la fin d'EMG-005, ainsi que l'entrée de journal qui les accompagne. Que doit-il être vrai avant la restitution, et que fait l'équipe pendant les trois orbites suivantes ?

3. **Chronologie d'EMG-004.** Le contact est perdu à 10:00 UTC. À l'aide des points de décision d'EMG-004 et de la minuterie de perte de commande d'EOSAT-1, tracez la chronologie des 72 heures suivantes : quand l'équipe envoie des commandes à l'aveugle, quand elle concentre son écoute, et quand le satellite bascule de transpondeur.

4. **Décroissance naturelle.** À l'aide de l'équation de décroissance d'une orbite circulaire $\mathrm{d}a/\mathrm{d}t = -\rho \sqrt{\mu a}/B$ avec $B$ = 77,9 kg/m² et une atmosphère exponentielle, estimez la durée de vie d'EOSAT-1 depuis 513 km à activité solaire moyenne. Comparez votre réponse aux 5,0 ans du §19.5.1, puis recommencez avec la densité multipliée par 0,35. Quelles hypothèses dominent le résultat ?

5. **Marge de retrait.** À l'aide de la sensibilité du tableau 19.3, combien de périgée perd-on si la campagne de retrait s'achève avec seulement 30 m/s réalisés ? Le satellite respecterait-il encore cinq ans au minimum solaire ? Que dit le rapport de retrait ?

6. **Ordre de passivation.** Un collègue propose d'ouvrir en premier le chemin de charge de la batterie dans EOL-001, « parce que c'est ce qui prend le plus de temps ». Expliquez ce qui pourrait mal tourner, en vous référant au tableau 17.6 du chapitre 17 et aux charges restantes du §19.6.

7. **Vérifier les dernières étapes.** Supposons qu'EOSAT-1 n'ait pas de balise UHF. Réécrivez l'ordre d'EOL-002 pour que le plus grand nombre possible d'étapes soient encore vérifiées, et indiquez quelle étape devient la dernière vérifiable.

8. **Rapport réglementaire.** Rédigez le plan du rapport final de réduction des débris à ISDE pour EOSAT-1, avec une ligne par rubrique, à l'aide des données qu'enregistrent NOM-014, EOL-001 et EOL-002.

9. **Envisat.** Lisez « Focus on space debris: Envisat » de l'ESA (référence 12). À l'aide de la chronologie de la figure 19.1, déterminez le dernier moment auquel une décision de retrait pour un satellite comme Envisat aurait encore pu réduire sa durée de vie orbitale, et ce qu'elle aurait coûté à la mission.

---

## Références

1. ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Science and Economic Development Canada, April 2026, Decisions D4, D5, D10, D11, D19, paragraph 99 and Annex. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
2. ISED, *N2 – Space Station Licences* (conditions of licence), Innovation, Science and Economic Development Canada, modified 24 April 2026, sections 15 and 19.3. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372)
3. Government of Canada, *Remote Sensing Space Systems Regulations* (SOR/2007-66), sections 12 and 23 and Schedule 1. [https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html](https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html)
4. ISO, *Space systems — Space debris mitigation requirements* (ISO 24113:2023), 4th edition, May 2023. [https://www.iso.org/standard/83494.html](https://www.iso.org/standard/83494.html)
5. IADC, *IADC Space Debris Mitigation Guidelines* (IADC-02-01 Rev. 4), Inter-Agency Space Debris Coordination Committee, 16 January 2025, reproduit sous la cote ONU A/AC.105/C.1/2025/CRP.9. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
6. IARU, *Controlling Space Station Transmitters*, Rev. 27, International Amateur Radio Union, 27 August 2010 (cite le numéro 22.1 du Règlement des radiocommunications de l'UIT). [https://www.iaru.org/wp-content/uploads/2019/12/controllingsatellites_v27.pdf](https://www.iaru.org/wp-content/uploads/2019/12/controllingsatellites_v27.pdf)
7. United Nations, *Convention on Registration of Objects Launched into Outer Space*, 1975, Article IV. [https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/registration-convention.html](https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/registration-convention.html)
8. Vallado, D. A., *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013, table de l'atmosphère exponentielle (le modèle de densité de l'estimation de décroissance d'EOSAT-1, cité dans subsystems/prop.yaml comme Table 8-4). Lecture complémentaire (non en accès libre).
9. ESA, « ERS satellite missions complete after 20 years », European Space Agency, 12 September 2011. [https://www.esa.int/Enabling_Support/Operations/ERS_satellite_missions_complete_after_20_years](https://www.esa.int/Enabling_Support/Operations/ERS_satellite_missions_complete_after_20_years)
10. ESA, « ESA declares end of mission for Envisat », press release N° 15-2012, 9 May 2012. [https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat](https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat)
11. NASA, « NASA Establishes Contact With STEREO Mission », NASA Goddard Space Flight Center, 22 August 2016. [https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission](https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission)
12. ESA, « Focus on space debris: Envisat », European Space Agency, 11 October 2012. [https://esa.int/Applications/Observing_the_Earth/Envisat/Focus_on_space_debris_Envisat](https://esa.int/Applications/Observing_the_Earth/Envisat/Focus_on_space_debris_Envisat)
13. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitre 3.
