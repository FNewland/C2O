# Plan d’essais (ébauche) : Northern Fire and Ice (walk)

> **ÉBAUCHE À REVOIR PAR L’ÉQUIPE. SpaceCDF a assemblé et ordonné ce plan à partir des entrées de vérification et des campagnes que l’équipe a modifiées. L’équipe décide : chaque section ci-dessous doit être lue, corrigée et signée par une personne.**

- Étude : Northern Fire and Ice (walk)
- Assemblé le : 2026-12-11 19:46 UTC

## 1. Objet et domaine

Ce plan dit comment on montrera que les exigences de Northern Fire and Ice (walk) sont satisfaites : quelles campagnes, dans quel ordre, sur quels modèles, avec quelles installations et sous quelle responsabilité. Il couvre 15 exigences et 24 entrées de vérification dans 16 campagnes.

Les méthodes suivent l’ECSS-E-ST-10-02C (essai, analyse, revue de conception, inspection) ; les niveaux vont de l’équipement au système et à l’orbite ; les étapes sont le développement, la qualification, la recette, l’avant-lancement et la recette en orbite (livres D2 §13.2, V1 §2.1).

## 2. Philosophie des modèles

Protovol : un seul modèle de vol essayé aux niveaux de qualification pour des durées de recette, avec des modèles d’ingénierie ou un banc à plat pour les essais électriques et logiciels.

Décidée par Bea Testperson le 2026-12-11.

Raison : One flight model fits the budget; the flat-sat engineering model carries the software and FDIR tests.

## 3. Enchaînement des essais

Ordre fixé par l’équipe ; une flèche signifie que la campagne suivante a besoin de la précédente. Les essais suivent la séquence de V1 §4.2 : un essai fonctionnel encadre chaque essai d’environnement.

```mermaid
flowchart LR
  C1["VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM)"]
  C2["VC-02 Analyses au niveau sous-système, closes à la CDR"]
  C3["VC-03 Analyses au niveau véhicule spatial, closes à la CDR"]
  C4["VC-04 Analyses au niveau système / segment, closes à la CDR"]
  C5["VC-05 Revue de conception au niveau système / segment, CDR"]
  C6["VC-06 Essai fonctionnel, équipement (recette, PFM)"]
  C7["VC-07 Essai fonctionnel, véhicule spatial (qualification, PFM)"]
  C8["VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM)"]
  C9["VC-09 Déploiement, véhicule spatial (qualification, PFM)"]
  C10["VC-10 Vibrations et chocs, véhicule spatial (qualification, PFM)"]
  C11["VC-11 Vide thermique, véhicule spatial (qualification, PFM)"]
  C12["VC-12 Compatibilité RF et CEM, véhicule spatial (qualification, PFM)"]
  C13["VC-13 Inspection au niveau véhicule spatial (recette)"]
  C14["VC-14 Bout en bout avec le segment sol, système / segment (qualification, EM)"]
  C15["VC-15 Inspection au niveau système / segment (recette)"]
  C16["VC-16 Recette en orbite"]
  C1 --> C6
  C6 --> C7
  C1 --> C8
  C7 --> C9
  C9 --> C10
  C10 --> C11
  C11 --> C12
  C6 --> C13
  C8 --> C14
  C6 --> C15
  C6 --> C16
```

1. VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM)
2. VC-02 Analyses au niveau sous-système, closes à la CDR
3. VC-03 Analyses au niveau véhicule spatial, closes à la CDR
4. VC-04 Analyses au niveau système / segment, closes à la CDR
5. VC-05 Revue de conception au niveau système / segment, CDR
6. VC-06 Essai fonctionnel, équipement (recette, PFM)
7. VC-07 Essai fonctionnel, véhicule spatial (qualification, PFM)
8. VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM)
9. VC-09 Déploiement, véhicule spatial (qualification, PFM)
10. VC-10 Vibrations et chocs, véhicule spatial (qualification, PFM)
11. VC-11 Vide thermique, véhicule spatial (qualification, PFM)
12. VC-12 Compatibilité RF et CEM, véhicule spatial (qualification, PFM)
13. VC-13 Inspection au niveau véhicule spatial (recette)
14. VC-14 Bout en bout avec le segment sol, système / segment (qualification, EM)
15. VC-15 Inspection au niveau système / segment (recette)
16. VC-16 Recette en orbite

## 4. Campagnes

### 4.1 VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM)

| | |
|---|---|
| Objectifs | OBD-SW-01: Plan executor unit tests |
| Exigences qu’elle clôt | OBD-SW-01 |
| Étape / Niveau | développement / équipement |
| Modèle ou article | EM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | OBD-SW-01: all pass |
| Rôle responsable | Communications et OBDH |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | - |
| Acceptée par | - |
| Pas encore acceptée par | Communications et OBDH |

### 4.2 VC-02 Analyses au niveau sous-système, closes à la CDR

| | |
|---|---|
| Objectifs | EPS-BAT-01: Battery thermal analysis |
| Exigences qu’elle clôt | EPS-BAT-01 |
| Étape / Niveau | développement / sous-système |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | EPS-BAT-01: 0 to 40 degC |
| Rôle responsable | Puissance |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | - |
| Acceptée par | - |
| Pas encore acceptée par | Puissance |

### 4.3 VC-03 Analyses au niveau véhicule spatial, closes à la CDR

| | |
|---|---|
| Objectifs | SYS-PNT-02: Pointing budget from the ADCS simulation, worst case of the year<br>SYS-STR-01: Finite-element analysis of the first mode<br>SYS-THM-01: Thermal network, hot and cold cases |
| Exigences qu’elle clôt | SYS-PNT-02, SYS-STR-01, SYS-THM-01 |
| Étape / Niveau | développement / véhicule spatial |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-PNT-02: <= 1.0 deg, 3 sigma<br>SYS-STR-01: >= 100 Hz<br>SYS-THM-01: every unit within limits, 10 K margin |
| Rôle responsable | [À RÉDIGER PAR L’ÉQUIPE] |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | - |
| Acceptée par | - |
| Pas encore acceptée par | SCAO, Structures et configuration, Thermique |

### 4.4 VC-04 Analyses au niveau système / segment, closes à la CDR

| | |
|---|---|
| Objectifs | MIS-DAT-04: Data-flow analysis from acquisition to delivery<br>MIS-SCI-10: Pointing and timing budget<br>MIS-DIS-01: Lifetime analysis at solar minimum with the drag sail |
| Exigences qu’elle clôt | MIS-DAT-04, MIS-DIS-01, MIS-SCI-10 |
| Étape / Niveau | développement / système / segment |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | MIS-DAT-04: <= 48 h<br>MIS-SCI-10: <= 120 m<br>MIS-DIS-01: >= 0.90 within 5 years |
| Rôle responsable | [À RÉDIGER PAR L’ÉQUIPE] |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | - |
| Acceptée par | - |
| Pas encore acceptée par | SCAO, Analyse de mission et opérations, Propulsion |

### 4.5 VC-05 Revue de conception au niveau système / segment, CDR

| | |
|---|---|
| Objectifs | REG-SPC-04: Review of the filing plan |
| Exigences qu’elle clôt | REG-SPC-04 |
| Étape / Niveau | développement / système / segment |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | REG-SPC-04: dates 12 months before launch |
| Rôle responsable | Communications et OBDH |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | - |
| Acceptée par | - |
| Pas encore acceptée par | Communications et OBDH |

### 4.6 VC-06 Essai fonctionnel, équipement (recette, PFM)

| | |
|---|---|
| Objectifs | ADC-PNT-01: Star tracker acceptance test |
| Exigences qu’elle clôt | ADC-PNT-01 |
| Étape / Niveau | recette / équipement |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | ADC-PNT-01: noise <= 10 arcsec |
| Rôle responsable | SCAO |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM) |
| Acceptée par | - |
| Pas encore acceptée par | SCAO |

### 4.7 VC-07 Essai fonctionnel, véhicule spatial (qualification, PFM)

| | |
|---|---|
| Objectifs | SYS-STR-01: Full functional test before and after each environmental test |
| Exigences qu’elle clôt | SYS-STR-01 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-STR-01: all functions pass |
| Rôle responsable | Ingénierie système |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-06 Essai fonctionnel, équipement (recette, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Ingénierie système |

### 4.8 VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM)

| | |
|---|---|
| Objectifs | SEG-SS-02: Closed-loop slew on the flat-sat<br>OBD-SW-01: Stored plan for 48 h on the flat-sat |
| Exigences qu’elle clôt | OBD-SW-01, SEG-SS-02 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | EM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SEG-SS-02: settled in < 60 s<br>OBD-SW-01: no ground contact needed |
| Rôle responsable | [À RÉDIGER PAR L’ÉQUIPE] |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM) |
| Acceptée par | - |
| Pas encore acceptée par | SCAO, Communications et OBDH |

### 4.9 VC-09 Déploiement, véhicule spatial (qualification, PFM)

| | |
|---|---|
| Objectifs | STR-ENV-01: Deployment of antennas and drag sail |
| Exigences qu’elle clôt | STR-ENV-01 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | STR-ENV-01: all deploy |
| Rôle responsable | Structures et configuration |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-07 Essai fonctionnel, véhicule spatial (qualification, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Structures et configuration |

### 4.10 VC-10 Vibrations et chocs, véhicule spatial (qualification, PFM)

| | |
|---|---|
| Objectifs | SYS-STR-01: Random vibration, 3 axes, protoflight level |
| Exigences qu’elle clôt | SYS-STR-01 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-STR-01: no shift > 5 % in the signature sweep |
| Rôle responsable | Structures et configuration |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-09 Déploiement, véhicule spatial (qualification, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Structures et configuration |

### 4.11 VC-11 Vide thermique, véhicule spatial (qualification, PFM)

| | |
|---|---|
| Objectifs | SYS-THM-01: Thermal vacuum cycling, 4 cycles<br>EPS-BAT-01: Thermal vacuum, battery temperatures logged |
| Exigences qu’elle clôt | EPS-BAT-01, SYS-THM-01 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-THM-01: functional test passed at each plateau<br>EPS-BAT-01: 0 to 40 degC |
| Rôle responsable | [À RÉDIGER PAR L’ÉQUIPE] |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-10 Vibrations et chocs, véhicule spatial (qualification, PFM) |
| Acceptée par | Puissance, Thermique |

### 4.12 VC-12 Compatibilité RF et CEM, véhicule spatial (qualification, PFM)

| | |
|---|---|
| Objectifs | SYS-RF-01: RF compatibility and emitted power test |
| Exigences qu’elle clôt | SYS-RF-01 |
| Étape / Niveau | qualification / véhicule spatial |
| Modèle ou article | PFM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-RF-01: within the licence mask |
| Rôle responsable | Communications et OBDH |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-11 Vide thermique, véhicule spatial (qualification, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Communications et OBDH |

### 4.13 VC-13 Inspection au niveau véhicule spatial (recette)

| | |
|---|---|
| Objectifs | STR-ENV-01: Fit check in the deployer and mass properties |
| Exigences qu’elle clôt | STR-ENV-01 |
| Étape / Niveau | recette / véhicule spatial |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | STR-ENV-01: fits; mass <= 4 kg |
| Rôle responsable | Structures et configuration |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-06 Essai fonctionnel, équipement (recette, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Structures et configuration |

### 4.14 VC-14 Bout en bout avec le segment sol, système / segment (qualification, EM)

| | |
|---|---|
| Objectifs | MIS-DAT-04: End-to-end test through the ground station network |
| Exigences qu’elle clôt | MIS-DAT-04 |
| Étape / Niveau | qualification / système / segment |
| Modèle ou article | EM |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | MIS-DAT-04: products delivered in < 48 h |
| Rôle responsable | Communications et OBDH |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM) |
| Acceptée par | - |
| Pas encore acceptée par | Communications et OBDH |

### 4.15 VC-15 Inspection au niveau système / segment (recette)

| | |
|---|---|
| Objectifs | REG-SPC-04: Inspection of the four licences |
| Exigences qu’elle clôt | REG-SPC-04 |
| Étape / Niveau | recette / système / segment |
| Modèle ou article | - |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | REG-SPC-04: four licences granted |
| Rôle responsable | Chef d’équipe |
| Installations et outils | [À RÉDIGER PAR L’ÉQUIPE] |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-06 Essai fonctionnel, équipement (recette, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Chef d’équipe |

### 4.16 VC-16 Recette en orbite

| | |
|---|---|
| Objectifs | SYS-PNT-02: Point at a star field in commissioning and compare with the catalogue<br>SN-02: Communities confirm the products of their sites in the first break-up season<br>MIS-SCI-10: Register scenes to Landsat in commissioning |
| Exigences qu’elle clôt | MIS-SCI-10, SN-02, SYS-PNT-02 |
| Étape / Niveau | recette en orbite / en orbite |
| Modèle ou article | flight |
| Montage | [À RÉDIGER PAR L’ÉQUIPE] |
| Critères de réussite | SYS-PNT-02: <= 1.0 deg, 3 sigma, over 10 targets<br>SN-02: 3 sites confirm<br>MIS-SCI-10: <= 120 m on 5 scenes |
| Rôle responsable | [À RÉDIGER PAR L’ÉQUIPE] |
| Installations et outils | mission control, star catalogue |
| Risques | [À RÉDIGER PAR L’ÉQUIPE] |
| A besoin d’abord de | VC-06 Essai fonctionnel, équipement (recette, PFM) |
| Acceptée par | - |
| Pas encore acceptée par | Client, Analyse de mission et opérations, Charge utile |

## 5. Correspondance exigences-essais

| Exigence | Méthode | Campagnes |
|---|---|---|
| SN-02 | Essai | VC-16 Recette en orbite |
| MIS-DAT-04 | Analyse, Essai | VC-04 Analyses au niveau système / segment, closes à la CDR; VC-14 Bout en bout avec le segment sol, système / segment (qualification, EM) |
| MIS-DIS-01 | Analyse | VC-04 Analyses au niveau système / segment, closes à la CDR |
| MIS-SCI-10 | Analyse, Essai | VC-04 Analyses au niveau système / segment, closes à la CDR; VC-16 Recette en orbite |
| REG-SPC-04 | Inspection, Revue de conception | VC-05 Revue de conception au niveau système / segment, CDR; VC-15 Inspection au niveau système / segment (recette) |
| SEG-SS-02 | Essai | VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM) |
| SYS-PNT-02 | Analyse, Essai | VC-03 Analyses au niveau véhicule spatial, closes à la CDR; VC-16 Recette en orbite |
| SYS-RF-01 | Essai | VC-12 Compatibilité RF et CEM, véhicule spatial (qualification, PFM) |
| SYS-STR-01 | Analyse, Essai | VC-03 Analyses au niveau véhicule spatial, closes à la CDR; VC-07 Essai fonctionnel, véhicule spatial (qualification, PFM); VC-10 Vibrations et chocs, véhicule spatial (qualification, PFM) |
| SYS-THM-01 | Analyse, Essai | VC-03 Analyses au niveau véhicule spatial, closes à la CDR; VC-11 Vide thermique, véhicule spatial (qualification, PFM) |
| ADC-PNT-01 | Essai | VC-06 Essai fonctionnel, équipement (recette, PFM) |
| EPS-BAT-01 | Analyse, Essai | VC-02 Analyses au niveau sous-système, closes à la CDR; VC-11 Vide thermique, véhicule spatial (qualification, PFM) |
| OBD-SW-01 | Essai | VC-01 Intégration logicielle sur banc à plat, équipement (développement, EM); VC-08 Intégration logicielle sur banc à plat, véhicule spatial (qualification, EM) |
| STR-ENV-01 | Essai, Inspection | VC-09 Déploiement, véhicule spatial (qualification, PFM); VC-13 Inspection au niveau véhicule spatial (recette) |

## 6. Lacunes de vérification ouvertes

SN-05: Aucune vérification : dites comment ce sera vérifié, ou consignez pourquoi ce n’est pas possible.

ADC-PNT-01: Vérifiée seulement sous le niveau de l’exigence : ajoutez une vérification à son niveau ou dites pourquoi la vérification inférieure suffit.
