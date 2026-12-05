# NOM-004 : Planification d'une manœuvre de maintien d'orbite

**Sous-système :** Propulsion / Flight Dynamics
**Phase :** NOMINAL
**Révision :** 1.0
**Approuvé par :** directeur des opérations de vol

## Objet
Planifier une manœuvre de delta-V — une **manœuvre d'évitement de débris (CAM)** ou une
**poussée de routine de compensation de la traînée / de maintien du demi-grand axe** — et la charger à
bord sous forme de séquence de télécommandes datées S11. La dynamique du vol (FDS)
produit le vecteur de manœuvre ; l'ingénieur propulsion vérifie la santé du système ;
le directeur de vol autorise l'exécution.

La propulsion d'EOSAT-1 est un propulseur ionique à grilles à iode de classe NPT30-I2
(0,80 mN, 60 W, Isp de dimensionnement 1165 s, 378 g d'iode solide), dimensionné pour
l'évitement de débris, un maintien d'orbite limité et le retrait de service en fin de vie (environ
354 m/s avec le plein). L'iode est abondant ; les ressources rares sont les heures de poussée
(environ 1500 h nominales), les cycles d'allumage et la puissance en période éclairée. Depuis cette
orbite, la décroissance naturelle prend environ 14 ans au minimum solaire : le retrait de service
(NOM-014 : 35,6 m/s en environ 460 arcs) est donc réservé. Maintenir `prop.dv_remaining` (0x0B0C)
à 40 m/s ou plus, et garder en réserve 170 h de durée de fonctionnement et 500 cycles à partir de
la mi-mission. Chaque arc entame les réserves d'évitement de collision et de retrait de service
— le bilan de dV est un bilan de sécurité, pas une jauge de carburant.

## Prérequis
- [ ] Satellite en phase NOMINAL ; aucune mise en sécurité FDIR active
- [ ] Santé de la propulsion vérifiée : `prop.state` (0x0B00) = 0 (SAFED),
      `prop.arm_inhibit_mask` (0x0B15) n'indique aucune inhibition verrouillée (bit 9 à zéro)
- [ ] Iode au-dessus du résidu : `prop.propellant_mass` (0x0B02) > 19 g ; un
      neutraliseur sain (0x0B1E ou 0x0B1F != 2)
- [ ] Enveloppe restante : `prop.dv_remaining` (0x0B0C) > dV prévu + 1.0 m/s
      de marge de réserve CAM
- [ ] Si l'indicateur de santé de la propulsion n'est PAS nominal : différer la manœuvre et
      exécuter d'abord CTG-028 (anomalie de propulsion)
- [ ] SoC de la batterie > 55 % : `eps.bat_soc` (0x0101) — la chauffe coûte 4 Wh, plus environ
      6 Wh puisés dans la batterie pendant un arc éclairé de 20 min à 60 W ; le verrouillage
      d'armement exige > 45 %

## Déroulement

### Étape 1 --- Conception de la manœuvre par le FDS
**Évaluer :** Pour une alerte de conjonction : distance d'évitement le long de la trace requise au
TCA, délai d'anticipation et dV qui en résulte (un écart de 500 m le long de la trace avec >= 3 orbites
d'anticipation demande ~9,8 mm/s, 14,7 mm/s à 2 orbites ; 0,05 m/s apporte une marge d'environ 5x).
À 0,80 mN, une CAM n'est pas une impulsion : 0,1 m/s demande environ 26 min de poussée après
12 min de chauffe ; décider au moins une orbite avant le TCA et centrer l'arc pour qu'il se termine
au soleil. Pour la compensation de la traînée : décroissance du demi-grand axe (SMA) depuis le
dernier arc (tendance de `prop.sma_km` 0x0B1A) et dV nécessaire pour rétablir le SMA de référence
(da = 2a*dv/v : 1,80 km pour 1,0 m/s ; un arc de 20 min fait 0,078 m/s, environ 0,14 km). La
compensation de la traînée représente environ 7,6 m/s par an, soit environ deux arcs par semaine.
**Note:** Les poussées rétrogrades (annulation d'une manœuvre d'évitement, correction d'un excès de relèvement) exigent un
lacet de 180 degrés vers une attente INERTIAL — à coordonner avec l'ingénieur AOCS.
**Consigner :** dv (m/s, au plus 0,5 par PROP_SET_BURN), direction (prograde/rétrograde),
date de début de l'arc (CUC), durée de poussée prévue et décalage d'AOS prévu.

### Étape 2 --- Contrôle de santé de la propulsion
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- activer la structure de servitude PROP
**Verify:** `prop.state` (0x0B00) = 0, `prop.tank_temp` (0x0B04) proche de l'ambiante
(un réservoir chaud laisse fuir l'iode), `prop.propellant_mass` (0x0B02) cohérente avec la
masse tenue à jour au sol, `prop.dv_remaining` (0x0B0C) couvre le plan,
`prop.arm_inhibit_mask` (0x0B15) conforme au motif attendu (réservoir froid + aucune poussée
chargée est normal à ce stade).
**GO/NO-GO:** Deux neutraliseurs en panne (0x0B1E et 0x0B1F = 2), ou iode en baisse avec le
réservoir froid -> NO-GO, exécuter CTG-028.

### Étape 3 --- Autorisation du directeur de vol
**Évaluer :** Conflits de poussée : prises de vue, vidages et désaturations sont inhibés
autour de la manœuvre (l'activité de planification `orbit_manoeuvre` déclare les
conflits). Confirmer la puissance : chauffe + allumage + poussée (environ 33 min) dans une
même période éclairée d'environ 61 min.
**GO/NO-GO:** Le FD autorise le vecteur de manœuvre et le passage d'exécution.

### Étape 4 --- Envoi des télécommandes datées S11
**TC:** `SCHEDULE_TC(exec_time_cuc=T-300, tc_data=TC)` (Service 11, Subtype 4) --- dater `PROP_SET_BURN` à T-5 min
**Note:** `tc_data` est le paquet de télécommande interne COMPLET, et non un mnémonique : construire d'abord `PROP_SET_BURN` et en incorporer les octets.
**TC:** `SCHEDULE_TC(exec_time_cuc=T-120, tc_data=TC)` (Service 11, Subtype 4) --- dater `PROP_ARM` à T-2 min
**Note:** `tc_data` est le paquet de télécommande interne COMPLET, et non un mnémonique : construire d'abord `PROP_ARM` et en incorporer les octets.
**TC:** `SCHEDULE_TC(exec_time_cuc=T, tc_data=TC)` (Service 11, Subtype 4) --- dater `PROP_EXECUTE` à T-0
**Note:** `tc_data` est le paquet de télécommande interne COMPLET, et non un mnémonique : construire d'abord `PROP_EXECUTE` et en incorporer les octets.
**Note:** PROP_ARM doit intervenir dans les 300 s qui suivent PROP_SET_BURN (la fenêtre d'armement)
et après la fin de la chauffe du réservoir — programmer HEATER_THRUSTER ON à T-15 min et
HEATER_AUTO_MODE(circuit=2) à T-3 min dans la même séquence S11, ou exécuter NOM-013
manuellement pendant le passage.
**TC:** `LIST_SCHEDULE` (Service 11, Subtype 16) --- demander la synthèse du plan bord
**Verify:** la synthèse liste les trois commandes aux dates CUC prévues.

### Étape 5 --- Passage de relais à l'exécution
**Note:** L'exécution, la surveillance en direct, les critères d'interruption et la restitution d'orbite
après poussée relèvent de NOM-013 (exécution d'une manœuvre de maintien d'orbite).

## Écarts
- **Indicateur de santé de la propulsion non nominal** -> différer, exécuter CTG-028.
- **Délai d'anticipation de la conjonction < 1 orbite** -> une CAM à faible poussée n'est plus
  efficace ; se coordonner avec l'autorité de surveillance pour obtenir une solution de TCA révisée
  plutôt que de tenter un arc tardif.
- **dv_remaining inférieur au plan + réserve** -> décision du FD : n'accepter d'entamer la réserve
  que face à une menace de conjonction réelle, jamais pour une compensation de traînée
  de routine.

**PROCÉDURE SUIVANTE :** NOM-013 (Exécution d'une manœuvre de maintien d'orbite)
