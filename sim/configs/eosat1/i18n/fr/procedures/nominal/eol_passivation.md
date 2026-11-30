# EOL-001 : Passivation de l'autonomie de bord et de l'énergie stockée
**Sous-système :** FDIR / Systèmes
**Phase :** FIN DE VIE
**Révision :** 0.1 --- 2026-11-28 (d'après la fiche EOL-001 du livre 2 (décision de l'auteur 13, 2026-11-28) ; numéros PUS selon l'ECSS-E-ST-70-41C)
**Approuvé par :** directeur des opérations de vol

## Objet
Ne rien laisser à bord qui puisse rallumer une charge, puis supprimer l'énergie stockée dans les roues et ouvrir la voie de charge de la batterie.

## État d'entrée
État final de NOM-014 (propergol épuisé, propulsion inhibée, ligne coupée), ou propulsion inutilisable et non-conformité consignée.

## Prérequis
- [ ] Revue de fin de vie passée ; fin de mission déclarée ; préavis envoyés (chapitre 19, § 19.4)
- [ ] Tous les produits, les mémoires de paquets et le journal d'événements au sol
- [ ] `prop.state` = 0 ; inhibition de la propulsion verrouillée ; `eps.pl_prop` = 0
- [ ] `eps.bat_soc` ≥ 70 %
- [ ] Trois passages suivants réservés, dont un avec un récepteur de balise UHF

## Télémesure requise
| Paramètre | ID | Valeur attendue |
|---|---|---|
| eps.bat_soc | 0x0101 | ≥ 70 % au départ ; en baisse après l'étape 5 |
| eps.bus_voltage | 0x0105 | ≥ 28,4 V jusqu'à l'étape 5 |
| eps.actual_charge_current_a | 0x0143 | 0 A après l'étape 5, au soleil |
| aocs.total_momentum | 0x025B | < 0,01 après l'étape 4 |
| eps.pl_aocs_wheels | 0x0117 | 0 après l'étape 4 |

## Déroulement

### Étape 1 --- Arrêter l'automatisation de bord
**Poste :** FDIR / Systèmes
**TC:** `DISABLE_SCHEDULE` (Service 11, Subtype 2)
**TC:** `DELETE_ALL_SCHEDULED` (Service 11, Subtype 3)
**TC:** `LIST_SCHEDULE` (Service 11, Subtype 16)
**TC:** `OBCP_STOP(proc_id=0)` (Service 18, Subtype 4) [CAUTION]
**TC:** `OBCP_STATUS_REPORT` (Service 18, Subtype 8)
**Verify:** Programme désactivé, vide ; aucune OBCP en cours

### Étape 2 --- Désactiver l'autonomie qui défairait la passivation
**Poste :** FDIR / Systèmes
**TC:** `EA_DISABLE(ea_id=4001)` (Service 19, Subtype 5)
**TC:** `EA_DISABLE(ea_id=4003)` (Service 19, Subtype 5)
**TC:** `MON_DISABLE` (Service 12, Subtype 16) — et les règles qu'elle arme [CAUTION]
**TC:** `EA_REPORT_DEFS` (Service 19, Subtype 10)
**Verify:** Rapport événement-action — les deux règles désactivées
**ATTENTION :** Le satellite ne se protège plus.
**GO/NO-GO:** GO du DV pour passiver

### Étape 3 --- Charge utile et refroidisseur coupés
**Poste :** EPS / TCS
**TC:** `EPS_POWER_OFF(line_index=3)` (Service 8, Subtype 1, func_id 20)
**TC:** `EPS_POWER_OFF(line_index=4)` (Service 8, Subtype 1, func_id 20)
**Verify:** `eps.pl_payload` = 0 et `eps.pl_fpa_cooler` = 0 sous 10 s

### Étape 4 --- Arrêter les roues, puis le contrôle d'attitude
**Poste :** SCAO (FDYN)
**TC:** `AOCS_SET_MOM_MGMT(enable=0, entry_pct=70, exit_pct=20)` (Service 8, Subtype 1, func_id 90)
**TC:** `AOCS_RW_RAMP_DOWN(wheel_idx=255, target_rpm=0)` (Service 8, Subtype 1, func_id 14)
**TC:** `AOCS_SET_MODE(mode=0)` (Service 8, Subtype 1, func_id 0)
**TC:** `EPS_POWER_OFF(line_index=7)` (Service 8, Subtype 1, func_id 20)
**Verify:** `aocs.total_momentum` < 0,01 sous 120 s, puis `aocs.mode` = 0 et `eps.pl_aocs_wheels` = 0
**ATTENTION :** Non contrôlé à partir d'ici.

### Étape 5 --- Ouvrir la voie de charge de la batterie
**Poste :** EPS / TCS
**TC:** `S2_EPS_CHARGE_REGULATOR(device_id=0x010F, state=0)` (Service 2, Subtype 1) [CRITICAL]
**Verify:** `eps.actual_charge_current_a` = 0 sous 60 s (au soleil) ; `eps.bat_soc` en baisse
**GO/NO-GO:** EOL-002 ce passage ou le suivant

## Abandon, attente et branchements
- **ABORT :** `eps.bus_voltage` < 28,4 V avant l'étape 5 : arrêter ; CTG-001, puis reprendre.
- **HOLD :** < 4 min de passage restant à une étape (1 à 4) : reprendre là au passage suivant.
- **IF :** Liaison perdue : rien en aveugle ; au passage suivant lire l'état, reprendre à la première étape non vérifiée (CTG-019 si silence).

## Postconditions
- [ ] Automatisation, surveillance de bord et actions sur événement radio arrêtées
- [ ] Charge utile, refroidisseur et roues arrêtés et hors tension ; contrôle d'attitude coupé
- [ ] Voie de charge ouverte, batterie en décharge ; émetteurs encore en marche

**PROCÉDURE SUIVANTE :** EOL-002 (Arrêt définitif des émetteurs) --- Ce passage ou le suivant
