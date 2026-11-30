# À propos de ce manuel

*Exploitation des missions spatiales* est un manuel ouvert consacré à la conduite d'un petit satellite : le travail qu'accomplit une équipe d'exploitation, de la séparation jusqu'à l'extinction, pour garder un engin spatial en bonne santé et lui faire remplir sa mission. Un seul engin, EOSAT-1, un CubeSat 6U d'observation de la Terre, est conduit du premier au dernier chapitre. Les parties I et II décrivent le centre d'exploitation, ses postes, ses boucles vocales, ses outils et ses données ; les parties III et IV accompagnent l'engin pendant le lancement, la mise en service, l'exploitation courante, les anomalies, les urgences et le retrait de service ; la partie V réunit les annexes de référence.

Il s'adresse aux étudiantes et étudiants de dernière année de premier cycle et des cycles supérieurs ainsi qu'aux jeunes ingénieures et ingénieurs qui ont abordé la conception des engins spatiaux et veulent maintenant savoir comment on les exploite, et à toute personne qui rejoint une équipe d'exploitation pour la première fois. C'est le volume O1 de la collection ouverte de manuels spatiaux ; il fait suite au volume D1, *Conception concourante d'engins spatiaux*.

**Fiches d'exploitation.** Les 73 fiches d'exploitation imprimées dans les parties III et IV sont reprises des procédures du simulateur et du système de contrôle de mission libres d'EOSAT-1 écrits par l'auteur, à l'exception de trois fiches de fin de vie rédigées pour le chapitre 19. Les fiches reprises du simulateur ont été vérifiées en les y exécutant, et chaque fiche est générée à partir de son fichier source par un script conservé avec les sources du manuel, de sorte qu'une fiche et la procédure qu'elle imprime restent concordantes.

**Valeurs numériques.** Chaque valeur relative à EOSAT-1 provient de la configuration du simulateur figée pour cette édition ou en est calculée. Le journal des valeurs publié avec les sources consigne la version de la configuration et la dérivation de chaque valeur : le lecteur peut ainsi vérifier n'importe quel chiffre, et une édition ultérieure pourra les mettre à jour tous ensemble.

**Figures reproductibles.** Chaque figure, tracé ou schéma, est dessinée par un court script Python conservé avec les sources, et les figures françaises proviennent des mêmes scripts. Une figure peut être redessinée lorsque les chiffres qui la sous-tendent changent, et le lecteur qui veut voir comment une courbe a été calculée peut lire le script.

**Sources et normes.** Les normes ECSS et CCSDS, les documents de la NASA et de l'ESA et les rapports d'accident et d'enquête publiés sont cités là où ils sont utilisés, et chaque référence a été vérifiée à la source. Les centres d'exploitation réels ne sont décrits qu'à partir de documents publics. Les normes qui ne sont pas en libre accès, comme ISA-101 et ISA-18.2, ne figurent qu'en lecture complémentaire et aucun contenu n'en est tiré. La référence complète de la télémesure, de la surveillance et de la FDIR d'EOSAT-1 est publiée en ligne (annexe B).

**Corrections, contributions et éditions futures.** Cette édition a un seul auteur humain, Franz Newland. Le manuel est ouvert : les corrections, les exercices améliorés, les nouvelles fiches, les nouvelles figures et les traductions sont les bienvenus par l'intermédiaire du dépôt du manuel, [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), et les collègues qui souhaitent collaborer aux éditions futures comme relecteurs, contributeurs de chapitres ou coauteurs sont invités à se manifester par ce même canal. Chaque contribution sera reconnue nommément dans l'édition qui l'intègre, avec une description du travail de chacun. Le rôle de l'IA générative dans la préparation de cette édition est décrit dans la « Déclaration — IA générative ».

---

# Licence

*Exploitation des missions spatiales : un manuel ouvert sur la conduite d'un petit satellite*, Franz Newland, est mis à disposition selon les termes de la licence Creative Commons Attribution 4.0 International (CC BY 4.0).

**Attribution.** En cas de réutilisation ou d'adaptation de cette œuvre, merci de l'attribuer comme suit :

> *Exploitation des missions spatiales : un manuel ouvert sur la conduite d'un petit satellite*, Franz Newland, CC BY 4.0.

Le résumé qui suit est adapté de l'acte (*deed*) Creative Commons de la licence CC BY 4.0 (creativecommons.org, lui-même sous licence CC BY 4.0). Il ne présente que certaines dispositions clés et ne remplace pas la licence.

**Vous êtes autorisé à :**

- **Partager** : copier, distribuer et communiquer le matériel par tous moyens et sous tous formats pour toute utilisation, y compris commerciale ;
- **Adapter** : remixer, transformer et créer à partir du matériel pour toute utilisation, y compris commerciale.

L'Offrant ne peut retirer les autorisations concédées par la licence tant que vous appliquez les termes de cette licence.

**Selon les conditions suivantes :**

- **Attribution** : vous devez créditer l'œuvre, intégrer un lien vers la licence et indiquer si des modifications ont été effectuées. Vous devez indiquer ces informations par tous les moyens raisonnables, sans toutefois suggérer que l'Offrant vous soutient ou soutient la façon dont vous avez utilisé son œuvre.
- **Pas de restrictions complémentaires** : vous n'êtes pas autorisé à appliquer des conditions légales ou des mesures techniques qui restreindraient légalement autrui à utiliser l'œuvre dans les conditions décrites par la licence.

Vous n'êtes pas tenu de vous conformer aux conditions de la licence pour des éléments du matériel appartenant au domaine public ou dans le cas où l'utilisation que vous souhaitez faire est couverte par une exception ou une limitation applicable. Aucune garantie n'est donnée. Il se peut que la licence ne vous donne pas toutes les permissions nécessaires pour l'utilisation que vous prévoyez ; par exemple, d'autres droits, tels que le droit à l'image, le droit au respect de la vie privée ou les droits moraux, peuvent limiter votre utilisation du matériel.

Le texte intégral de la licence (code juridique) est disponible à l'adresse [https://creativecommons.org/licenses/by/4.0/legalcode.fr](https://creativecommons.org/licenses/by/4.0/legalcode.fr).

**Les fiches d'exploitation et le simulateur.** Les procédures imprimées sous forme de fiches proviennent du simulateur EOSAT-1 de l'auteur, publié sous la licence publique générale GNU v3.0 (GPL-3.0). L'auteur, qui détient les droits sur ces procédures, les publie dans ce manuel sous CC BY 4.0. Le logiciel du simulateur reste sous GPL-3.0.

**Matériel de tiers.** Les normes, manuels, rapports et articles cités ou résumés dans ce manuel restent la propriété de leurs éditeurs et sont cités là où ils sont utilisés ; aucun tableau ni aucune figure n'a été reproduit ou adapté d'une source dont tous les droits sont réservés. Les logiciels et les centres d'exploitation nommés dans le texte sont des exemples ; les citer ne vaut pas recommandation, et leurs marques appartiennent à leurs propriétaires. Le logo AIA de Peters (2023), reproduit sur la page des crédits, est publié selon ses propres conditions CC BY-NC-SA 4.0, qui régissent sa réutilisation indépendamment de la licence CC BY 4.0 de ce manuel.

---

# Déclaration — IA générative

Ce manuel a été rédigé par Franz Newland avec l'assistance de l'IA générative, en l'occurrence les modèles Claude d'Anthropic, utilisés au moyen de Claude et de Claude Code. L'IA est un outil. Elle ne détient ni la qualité d'auteur ni de droit d'auteur, elle ne figure comme contributrice ni dans le manuel ni dans ses notices ISBN, et l'auteur a dirigé son travail, vérifié ses résultats et répond de chaque affirmation, chaque valeur, chaque figure, chaque fiche et chaque référence du manuel.

**Ce qu'a fait l'IA.** Pour la première édition, elle a servi à : transformer en chapitres de manuel les documents de cours, les manuels du simulateur et les procédures d'exploitation de l'auteur ; rédiger des exercices, des synthèses et le texte des sections ; convertir les procédures du simulateur en fiches imprimées et les vérifier par rapport à la configuration du simulateur ; établir le journal des valeurs ; écrire les scripts qui dessinent les figures et la couverture, ainsi que le logiciel de composition du livre et de ses fiches ; relire les versions chapitre par chapitre par rapport à la configuration de référence du simulateur ; vérifier chaque référence à la source et remplacer celles qui étaient introuvables ou qui renvoyaient à des sources fermées ; et traduire le texte anglais pour l'édition française. Les références inventées ou mal attribuées sont une défaillance connue de l'IA générative, et certaines ont été trouvées et supprimées dans les documents de départ ; c'est pourquoi chaque référence de cette édition a été vérifiée.

**Ce qu'a fait l'auteur.** Le choix de l'engin d'exemple, le périmètre du manuel, les règles d'exploitation adoptées sur les fiches, les arbitrages consignés pendant les revues et la décision finale sur chaque modification relèvent de l'auteur. L'auteur a aussi écrit le simulateur et le système de contrôle de mission dont proviennent les fiches, et il y a exécuté les fiches.

L'attribution suit les logos pour une utilisation transparente de l'IA de Peters (2023). Le sigle qui s'applique à ce manuel est **AIA (aidé de l'intelligence artificielle)** : le manuel a été rédigé par son auteur humain avec l'aide d'outils d'IA, qu'il a dirigés et dont il a vérifié les productions ; il ne relève ni de GIA (généré par l'intelligence artificielle) ni de NIA (non-recours à l'intelligence artificielle). Le logo AIA est reproduit sur la page des crédits avec la mention « Logos pour une utilisation transparente de l'intelligence artificielle © 2023 Martine Peters, sous licence CC BY-NC-SA 4.0 » (Peters, M., *Logos pour une utilisation transparente de l'intelligence artificielle*, Université du Québec en Outaouais, 2023, [https://mpeters.uqo.ca/logos-ia-fr-peters-2023/](https://mpeters.uqo.ca/logos-ia-fr-peters-2023/)).

Les personnes qui adaptent ce manuel sont invitées à conserver la même pratique et à indiquer où et comment l'IA générative a été utilisée. Le recours à l'IA n'est pas attendu, mais toute utilisation devrait être déclarée.

---

# Colophon

Le manuel est écrit en Markdown, un fichier par chapitre, avec les mathématiques en notation LaTeX. Les fiches d'exploitation sont générées à partir de leurs fichiers de procédure, les figures par des scripts Python avec matplotlib, et les équations sont composées en graphiques vectoriels. Les chapitres sont concaténés, convertis en HTML et rendus en PDF par WeasyPrint, qui écrit aussi les balises de structure qu'utilisent les lecteurs d'écran. Le texte courant est composé en Crimson Text, et les titres, les fiches et les figures en Montserrat, deux polices sous SIL Open Font License fournies avec les sources ; la page mesure 6,14 × 9,21 po, selon la maquette de la collection ouverte de manuels spatiaux. La couverture est dessinée par un script conservé avec les sources : le diagramme de ciel des passages d'EOSAT-1 au-dessus de la station de Svalbard pendant une journée, au-dessus de la chronologie des contacts du réseau de cinq stations, calculés à partir de la configuration figée du simulateur.
