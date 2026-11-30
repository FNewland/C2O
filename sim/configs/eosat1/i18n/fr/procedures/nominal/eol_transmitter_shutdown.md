# EOL-002 : Arrêt définitif des émetteurs
**Sous-système :** TT&C
**Phase :** FIN DE VIE
**Révision :** 0.1 --- 2026-11-28 (d'après la fiche EOL-002 du livre 2 (décision de l'auteur 13, 2026-11-28) ; numéros PUS selon l'ECSS-E-ST-70-41C)
**Approuvé par :** directeur des opérations de vol

## Objet
Mettre fin définitivement à toute émission d'EOSAT-1, en vérifiant chaque étape jusqu'à la dernière commande.

## État d'entrée
État final d'EOL-001 : automatisation et actions sur événement radio désactivées ; charge utile, refroidisseur et roues coupés ; voie de charge de la batterie ouverte, état de charge en baisse.

## Prérequis
- [ ] EOL-001 achevée pendant ce passage ou le précédent ; `eps.actual_charge_current_a` = 0
- [ ] `eps.bat_soc` > 40 % (au-dessus du seuil de délestage de l'émetteur à 27,2 V)
- [ ] Un récepteur de balise UHF en visibilité pour ce passage ; bande S et UHF réservées pour les deux passages suivants
- [ ] Le DV et le chef de mission conviennent que rien n'est envoyé après l'étape 4

## Télémesure requise
| Paramètre | ID | Valeur attendue |
|---|---|---|
| ttc.pa_on | 0x0516 | 1, puis 0 après l'étape 2 |
| ttc.beacon_tx_on | 0x0526 | 1 jusqu'à l'étape 4 |
| eps.bat_soc | 0x0101 | > 40 %, en baisse |

## Déroulement

### Étape 1 --- Relevé final
**Poste :** TT&C
**TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27)
**TC:** `HK_REQUEST(sid=6)` (Service 3, Subtype 27)
**TC:** `HK_REQUEST(sid=4)` (Service 3, Subtype 27)
**Verify:** Les trois rapports reçus et archivés ; valeurs consignées pour le rapport de retrait
**GO/NO-GO:** GO du DV pour l'arrêt

### Étape 2 --- Amplificateur bande S coupé
**Poste :** TT&C
**TC:** `TTC_PA_OFF` (Service 8, Subtype 1, func_id 67) — la liaison descendante bande S s'arrête [CAUTION]
**Verify:** Porteuse bande S perdue à la station sous 10 s
**Verify:** Rapport balise suivant (≤ 30 s) — `ttc.pa_on` = 0
**SINON :** Répéter une fois ; si la porteuse persiste, ATTENTE et analyse avant l'étape 3.

### Étape 3 --- Émetteur bande S coupé
**Poste :** TT&C
**TC:** `EPS_TRANSPONDER_TX(on=0)` (Service 8, Subtype 1, func_id 18) — seconde inhibition, indépendante
**Verify:** Aucune porteuse bande S pendant le reste du passage ; heure d'envoi consignée
**Verify:** Balise toujours reçue ; `ttc.pa_on` = 0

### Étape 4 --- Balise UHF coupée — dernière commande
**Poste :** FDIR / Systèmes
**TC:** `TTC_BEACON_TX_OFF` (Service 8, Subtype 1, func_id 98) — la dernière émission s'arrête [CRITICAL]
**Verify:** Aucun paquet balise sous 60 s (deux périodes de balise)
**ATTENTION :** Plus rien n'est envoyé à EOSAT-1 après cette étape.
**GO/NO-GO:** Le DV déclare le satellite silencieux ; consigner l'heure (UTC)

### Étape 5 --- Passages d'écoute
**Poste :** TT&C
**Action:** Écouter en bande S et en UHF aux deux passages programmés suivants. Ne rien envoyer.
**Verify:** Aucune porteuse sur l'une ou l'autre bande aux deux passages
**SINON :** Ne pas commander ; consigner la réception ; le DV et le chef de mission décident ; le signaler dans EOL-003.
**GO/NO-GO:** Perte du signal confirmée — passer à EOL-003

## Abandon, attente et branchements
- **ABORT :** Une des étapes 1 à 3 non vérifiée — ne pas envoyer l'étape 4 ; la balise est le seul moyen restant de voir le satellite.
- **HOLD :** Aucun récepteur de balise en visibilité — s'arrêter après l'étape 1 ; reprendre à un passage qui en a un.

## Postconditions
- [ ] Amplificateur et émetteur bande S coupés ; balise UHF coupée
- [ ] Perte du signal confirmée à deux passages ; aucune commande envoyée après l'étape 4
- [ ] Servitude finale et heure de la dernière émission consignées

**PROCÉDURE SUIVANTE :** EOL-003 (Rapports de retrait et clôture) --- Au sol uniquement
