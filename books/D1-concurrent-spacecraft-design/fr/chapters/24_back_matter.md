# À propos de ce manuel

*Concurrent Spacecraft Design* (*Conception concourante d'engins spatiaux*) est un manuel ouvert consacré à la conception de petits engins spatiaux selon la méthode de l'ingénierie concourante. Il conduit une mission d'un besoin exprimé, en passant par les exigences, le choix de l'orbite, l'architecture et le dimensionnement des sous-systèmes, jusqu'à la vérification, aux coûts, à la revue de conception, au segment sol et aux opérations, avec deux exemples fil rouge de CubeSats, un engin 3U d'observation de la Terre (EOSat-3U) et un démonstrateur 1U à magnétomètre (UniSat-1), suivis dans chaque chapitre. La partie IV présente une fiche pour chaque poste d'ingénierie d'une table de conception concourante ; la partie V démontre les équations à partir des premiers principes.

Il s'adresse aux étudiantes et étudiants de dernière année de premier cycle et des cycles supérieurs ainsi qu'aux jeunes ingénieures et ingénieurs qui possèdent une formation d'ingénieur mais aucune expérience préalable de la conception d'engins spatiaux, et aux ingénieures et ingénieurs en activité qui souhaitent un exposé compact, adossé aux normes, de la manière dont les composantes d'une mission se contraignent mutuellement. Chaque chapitre comporte des objectifs d'apprentissage, une synthèse, des exercices et des références ; les exercices ne nécessitent aucun logiciel au-delà d'une calculatrice ou d'un tableur.

**Figures reproductibles.** Toutes les figures tracées de ce manuel sont générées de façon procédurale par un court script conservé avec les sources du manuel, à partir de données numériques reproductibles. Aucune courbe n'est dessinée à la main : une figure peut être régénérée lorsque les chiffres sous-jacents changent, et le lecteur qui veut voir comment une courbe a été calculée peut lire le script qui l'a tracée. Les schémas sont dessinés sous forme de graphiques vectoriels dans les sources.

**Exemples calculés avec l'outil.** Chaque exemple numérique résolu (les bilans d'EOSat-3U et d'UniSat-1, les durées orbitales, les bouclages de liaison, les cas thermiques, les cumuls de coûts) a été calculé avec l'outil libre SpaceCDF décrit à l'annexe A, à partir de descripteurs de mission publiés avec lui, puis vérifié à la main à l'aide des équations données dans le texte et démontrées dans la partie V. Lorsque les éditeurs de cette édition ont relevé une erreur de calcul dans une version antérieure, la valeur corrigée est utilisée de façon cohérente dans chaque chapitre qui la cite, et la démonstration de la partie V présente le calcul corrigé. Le lecteur qui veut reproduire un exemple peut exécuter le descripteur publié ; celui qui veut en contester un peut suivre la démonstration.

**Normes.** Les normes ECSS, les manuels de la NASA et les ouvrages SMAD sont cités là où ils sont utilisés. Les ouvrages qui ne sont pas en libre accès, dont les ouvrages SMAD, ne figurent qu'en lecture complémentaire : lorsqu'il existe une source libre ou du domaine public pour un fait, une valeur ou une équation, c'est elle qui est citée. Lorsque la formulation d'une norme et la pratique courante diffèrent, comme pour les méthodes de vérification du chapitre 14, le manuel indique ce qui relève de l'une et de l'autre.

**Corrections, contributions et éditions futures.** Cette édition a un seul auteur humain, Franz Newland. Le manuel est ouvert : les corrections, les exercices améliorés, les nouvelles figures, les nouveaux exemples et les traductions sont les bienvenus par l'intermédiaire du dépôt indiqué à l'annexe A, et les collègues qui souhaitent collaborer aux éditions futures (comme relecteurs, contributeurs de chapitres ou coauteurs) sont invités à se manifester par ce même canal. Chaque contribution sera reconnue nommément dans l'édition qui l'intègre, avec une description du travail de chacun. Le rôle de l'IA générative dans la préparation de cette édition est décrit séparément dans la « Déclaration — IA générative ».

---

# Licence

*Concurrent Spacecraft Design : An Open Textbook*, Franz Newland et collaborateurs, est mis à disposition selon les termes de la licence Creative Commons Attribution 4.0 International (CC BY 4.0).

**Attribution.** En cas de réutilisation ou d'adaptation de cette œuvre, merci de l'attribuer comme suit :

> *Concurrent Spacecraft Design : An Open Textbook*, Franz Newland et collaborateurs, CC BY 4.0.

Le résumé qui suit est adapté de l'acte (*deed*) Creative Commons de la licence CC BY 4.0 (creativecommons.org, lui-même sous licence CC BY 4.0). Il ne présente que certaines dispositions clés et ne remplace pas la licence.

**Vous êtes autorisé à :**

- **Partager** : copier, distribuer et communiquer le matériel par tous moyens et sous tous formats pour toute utilisation, y compris commerciale ;
- **Adapter** : remixer, transformer et créer à partir du matériel pour toute utilisation, y compris commerciale.

L'Offrant ne peut retirer les autorisations concédées par la licence tant que vous appliquez les termes de cette licence.

**Selon les conditions suivantes :**

- **Attribution** : vous devez créditer l'œuvre, intégrer un lien vers la licence et indiquer si des modifications ont été effectuées. Vous devez indiquer ces informations par tous les moyens raisonnables, sans toutefois suggérer que l'Offrant vous soutient ou soutient la façon dont vous avez utilisé son œuvre.
- **Pas de restrictions complémentaires** : vous n'êtes pas autorisé à appliquer des conditions légales ou des mesures techniques qui restreindraient légalement autrui à utiliser l'œuvre dans les conditions décrites par la licence.

Vous n'êtes pas tenu de vous conformer aux conditions de la licence pour des éléments du matériel appartenant au domaine public ou dans le cas où l'utilisation que vous souhaitez faire est couverte par une exception ou une limitation applicable. Aucune garantie n'est donnée. Il se peut que la licence ne vous donne pas toutes les permissions nécessaires pour l'utilisation que vous prévoyez ; par exemple, d'autres droits, tels que le droit à l'image, le droit au respect de la vie privée ou les droits moraux, peuvent limiter votre utilisation du matériel.

Le texte intégral de la licence (code juridique) est disponible à l'adresse [https://creativecommons.org/licenses/by/4.0/legalcode.fr](https://creativecommons.org/licenses/by/4.0/legalcode.fr).

**Matériel de tiers.** Les normes, manuels et articles cités ou résumés dans ce manuel restent la propriété de leurs éditeurs et sont cités là où ils sont utilisés. Les tableaux qui reproduisent des œuvres du gouvernement des États-Unis (normes et manuels de la NASA et du GSFC, définitions des TRL de la NASA) et la CubeSat Design Specification, que Cal Poly classe dans le domaine public, sont signalés comme tels à l'endroit où ils sont utilisés ; aucun tableau ni aucune figure n'a été reproduit ou adapté d'une source dont tous les droits sont réservés. Les produits de fournisseurs nommés dans les exemples résolus sont des exemples représentatifs ; les citer ne vaut pas recommandation, et leurs marques appartiennent à leurs propriétaires. Le logo AIA de Peters (2023), reproduit sur la page des crédits et mentionné dans la déclaration ci-dessous, est publié selon ses propres conditions CC BY-NC-SA 4.0, qui régissent sa réutilisation indépendamment de la licence CC BY 4.0 de ce manuel.

---

# Déclaration — IA générative

Ce manuel a été rédigé par Franz Newland avec l'assistance de l'IA générative, en l'occurrence les modèles Claude d'Anthropic, utilisés au moyen de Claude et de Claude Code. L'IA est un outil. Elle ne détient ni la qualité d'auteur ni de droit d'auteur, elle ne figure comme contributrice ni dans le manuel ni dans ses notices ISBN, et l'auteur a dirigé son travail, vérifié ses résultats et répond de chaque affirmation, chaque valeur, chaque figure et chaque référence du manuel.

**Ce qu'a fait l'IA.** Pour la première édition, elle a servi à : convertir en texte de manuel les documents de cours antérieurs de l'auteur et les restructurer en chapitres ; rédiger des exercices, des résumés et le texte des exemples résolus ; écrire les scripts qui génèrent les figures et la couverture, ainsi que le logiciel de composition du livre ; traduire le texte anglais pour l'édition française ; et, lors d'une revue en novembre 2026, vérifier chaque référence et chaque lien, rechercher du texte copié de sources publiées, remplacer les citations par des sources du domaine public ou en libre accès, recalculer les bilans d'ingénierie après une nouvelle sélection des équipements d'après leurs fiches techniques actuelles, et contrôler les figures. Cette revue a repéré et supprimé des références inexistantes et des citations introuvables. Ces erreurs sont une défaillance connue de l'IA générative, et c'est la raison pour laquelle chaque référence de cette édition a été vérifiée à la source. Les exemples numériques ont été calculés avec l'outil SpaceCDF (annexe A) et des scripts de calcul publiés, puis vérifiés à l'aide des équations de la partie V.

**Ce qu'a fait l'auteur.** Les concepts de mission, le choix de ce qui est inclus ou omis, le cadrage éditorial, les arbitrages d'ingénierie consignés pendant la revue et la décision finale sur chaque modification relèvent de l'auteur.

L'attribution suit les logos pour une utilisation transparente de l'IA de Peters (2023). Le sigle qui s'applique à ce manuel est **AIA (aidé de l'intelligence artificielle)** : le manuel a été rédigé par son auteur humain avec l'aide d'outils d'IA, qu'il a dirigés et dont il a vérifié les productions ; il ne relève ni de GIA (généré par l'intelligence artificielle) ni de NIA (non-recours à l'intelligence artificielle). Le logo AIA est reproduit sur la page des crédits avec la mention « Logos pour une utilisation transparente de l'intelligence artificielle © 2023 Martine Peters, sous licence CC BY-NC-SA 4.0 » (Peters, M., *Logos pour une utilisation transparente de l'intelligence artificielle*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/logos-ia-fr-peters-2023/](https://mpeters.uqo.ca/logos-ia-fr-peters-2023/)). Le logo AIA est utilisé selon ses propres conditions de licence, qui diffèrent de la licence de ce manuel (voir la page Licence ci-dessus).

Les personnes qui adaptent ce manuel sont invitées à conserver la même pratique : indiquer où et comment l'IA générative a été utilisée. Le recours à l'IA n'est pas attendu, mais toute utilisation devrait être déclarée.

---

# Colophon

Le manuel est rédigé en Markdown, à raison d'un fichier par chapitre, avec les mathématiques en notation LaTeX ; les figures tracées sont générées par des scripts matplotlib conservés avec les sources, et les schémas sont en SVG intégré. Les chapitres sont concaténés dans l'ordre, convertis en HTML, puis rendus en PDF par WeasyPrint. Le texte courant est composé en Crimson Text, les titres, figures et schémas en Montserrat, deux polices sous SIL Open Font License fournies avec les sources ; le format de page est de 6,14 × 9,21 po, dans le style maison de *Because we need you: Learning advocacy for educational change* (2025). La couverture est générée par un script conservé avec les sources, à partir d'une journée de traces au sol héliosynchrones calculées, sur les traits de côte Natural Earth (domaine public).
