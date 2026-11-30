# CTG-022 : Isolation d'une panne de bus CAN (RETIRÉE)

**Catégorie :** Contingence
**Statut :** RETIRÉE le 2026-11-28 (décision de l'auteur 11, référence du livre 2) --- remplacée par CTG-017
**Poste responsable :** FDIR / Systèmes

## Avis de retrait
Cette carte est retirée et ne doit pas être utilisée en vol. Elle faisait presque double emploi
avec CTG-017 (Basculement sur panne de bus), et les deux cartes avaient divergé. CTG-017 est la
procédure de référence pour une panne de bus CAN : diagnostic à partir de `obdh.can_bus_status`,
`OBC_SELECT_BUS` vers le bus sain, puis contrôle des sous-systèmes.

Utiliser **CTG-017** (`contingency/bus_failure_switchover.md`) à la place. Toutes les
procédures et fiches de poste qui renvoyaient à CTG-022 renvoient désormais à CTG-017.

Ce fichier est conservé pour que l'identifiant reste résolu dans l'index des procédures
et dans les anciens supports de cours. Il ne commande rien ; l'index le déclare
`advisory: true`, de sorte que le MCS ne le propose pas à l'exécution. L'ancien texte
reste disponible dans l'historique du dépôt.
