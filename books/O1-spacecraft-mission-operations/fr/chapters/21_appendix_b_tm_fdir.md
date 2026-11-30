# Annexe B — Référence de télémesure, de surveillance et de FDIR (en ligne)

La référence complète de télémesure, de surveillance et de détection, isolation et reprise des pannes (FDIR) d'EOSAT-1 occupe plusieurs dizaines de pages de tableaux ; elle est donc publiée en ligne, avec les autres ressources libres du livre, à l'adresse **<online appendix URL>**.

L'annexe en ligne est produite par un script, publié avec les sources du livre, directement à partir de la configuration du simulateur à la version de référence du livre. Rien n'y est saisi à la main : elle concorde donc avec le satellite que conduisent les fiches, et elle est régénérée à chaque modification de cette configuration. Comme dans les chapitres, les paramètres, les événements et les commandes sont désignés par leurs identifiants EOSAT-1, les télécommandes sont notées TC[s,st], et aucun identifiant numérique n'est donné. Le tableau B.1 en présente le contenu ; les tableaux en ligne sont numérotés à partir du tableau B.2.

**Tableau B.1** — Contenu de l'annexe B en ligne.

| Section | Contenu |
|---|---|
| B.1 Paramètres de télémesure | Chaque paramètre du satellite, par sous-système : unité, signification, limites sol jaune et rouge, paquet de servitude qui le transporte, et fiche proposée lorsqu'il passe en alarme |
| B.2 Grandeurs calculées au sol | Les valeurs calculées au sol, comme l'état de charge prévu en sortie d'éclipse et le temps restant avant une limite |
| B.3 Paquets de servitude | Les paquets périodiques et leurs intervalles par défaut |
| B.4 Événements | Chaque événement de bord avec sa gravité, sa signification et sa fiche |
| B.5 Surveillance de bord | Chaque définition du service PUS 12 : limites, gravité, répétition et conditions de validité, et règle qu'elle arme |
| B.6 Règles d'événement-action | Chaque règle du service PUS 19 : déclencheur, côté de la limite, fonction exécutée par le satellite, et activation ou non au lancement |
| B.7 Logique FDIR et échelle d'escalade | Règles de seuil et niveaux ; échelle de protection en tension du bus ; niveaux de délestage ; cascades de pannes ; escalade de la reprise ; procédures FDIR de bord |
| B.8 Gestion des règles depuis le sol | Les télécommandes qui activent, désactivent, ajoutent, suppriment et rapportent les surveillances et les règles |
| B.9 De l'alarme à la fiche | La fiche que le système de contrôle de mission propose pour chaque sous-système, et les titres des fiches citées |

Lisez-la avec deux précautions. Elle ne décrit qu'EOSAT-1 : les limites, les règles et l'échelle d'un autre satellite diffèrent, même lorsque la structure est la même. Et elle dit ce que le satellite fait de lui-même ; dire ce que l'équipe doit faire est le rôle des fiches et de la méthode de traitement des anomalies du chapitre 17.
