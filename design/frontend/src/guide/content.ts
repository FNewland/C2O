/**
 * Help for every task and every screen a task uses (WP7, winter 2027), in English and
 * International French. Pure data: no imports (tests/test_guide_logic.py checks that every task
 * has both languages, the house writing rules and a book section).
 *
 * A task text says what must be decided, what to weigh and where the numbers come from. It never
 * gives the answer. Worked micro-examples are from the course's design example, Northern Fire and
 * Ice (design/configs/examples/nfi); they show how one team reasoned and are marked as such.
 * Book sections are those of "Concurrent Spacecraft Design" (books/D1-concurrent-spacecraft-design).
 * Videos: ids of video/storyboards (the winter 2027 videos by their pipeline ids, video/new_video_ids.yaml).
 */

export type Lang2 = { en: string; fr: string }
export interface StepText { text: Lang2; /** where the step is done; 'task' = the task's own screen */ go?: 'task' | { level: number; panel: string; section?: string } }
export interface TaskText {
  title: Lang2
  why: Lang2
  produce: Lang2
  done: Lang2
  consider: Lang2[]
  steps: StepText[]
  example?: Lang2
  mistakes: Lang2[]
  book: string
  videos: string[]
  /** other volumes of the series, e.g. "D2 §13.2, V1 §2.1" (winter 2027) */
  more?: string
}

const L = (en: string, fr: string): Lang2 => ({ en, fr })

/** French typography at display time: no-break spaces before : ; ? ! and inside « ». */
export function frTypo(s: string): string {
  return s.replace(/ :/g, ' :').replace(/ ([;?!])/g, ' $1').replace(/« /g, '« ').replace(/ »/g, ' »')
}
export function pickText(t: Lang2 | undefined, lang: string | undefined): string {
  if (!t) return ''
  return (lang || 'en').startsWith('fr') ? frTypo(t.fr || t.en) : t.en
}

export const ROLE_SUBSYSTEM: Record<string, Lang2> = {
  payload_lead: L('payload', 'charge utile'),
  power_engineer: L('power subsystem', 'sous-système de puissance'),
  aocs_engineer: L('attitude and orbit control subsystem', 'sous-système de contrôle d’attitude et d’orbite'),
  comms_engineer: L('communications and data handling subsystems', 'sous-systèmes de communications et de gestion de bord'),
  thermal_engineer: L('thermal control subsystem', 'sous-système de contrôle thermique'),
  structures_engineer: L('structure', 'structure'),
  propulsion_engineer: L('propulsion and disposal subsystem', 'sous-système de propulsion et de désorbitation'),
}

export const KIND_TEXT: Record<string, Lang2> = {
  routine: L('Preparation', 'Préparation'),
  judgement: L('Your judgement', 'Votre jugement'),
  collaborative: L('Decide together', 'À décider ensemble'),
}

export const TASK_TEXT: Record<string, TaskText> = {
  // ─── week 1 ────────────────────────────────────────────────────────────────
  'w1.need': {
    title: L('State the mission need', 'Énoncer le besoin de mission'),
    why: L('Every later choice is judged against the need. A need that names a solution ("a 3U CubeSat with a camera") closes options before anyone has compared them.',
      'Chaque choix ultérieur est jugé par rapport au besoin. Un besoin qui nomme une solution (« un CubeSat 3U avec une caméra ») ferme des options avant toute comparaison.'),
    produce: L('A problem statement, the stakeholders with what each needs, and at least two objectives with a measure.',
      'Un énoncé du problème, les parties prenantes avec ce dont chacune a besoin, et au moins deux objectifs assortis d’une mesure.'),
    done: L('The problem statement says who is affected and what happens if nothing is done; each objective can be checked with a number.',
      'L’énoncé du problème dit qui est concerné et ce qui se passe si rien n’est fait ; chaque objectif se vérifie par un nombre.'),
    consider: [
      L('Who would notice if the mission did not exist, and what would they lose?', 'Qui remarquerait l’absence de la mission, et qu’y perdrait-il ?'),
      L('Which stakeholders pay, which use the data, which can stop the mission (regulators)?', 'Quelles parties prenantes financent, lesquelles utilisent les données, lesquelles peuvent arrêter la mission (autorités) ?'),
      L('Can each objective fail? If no result could count as failure, it has no measure yet.', 'Chaque objectif peut-il échouer ? Si aucun résultat ne compterait comme un échec, il n’a pas encore de mesure.'),
    ],
    steps: [
      { text: L('Read the need as it stands and correct it with your team.', 'Relisez le besoin tel qu’il est et corrigez-le avec votre équipe.'), go: 'task' },
      { text: L('Record why these stakeholders are the primary ones.', 'Consignez pourquoi ces parties prenantes sont les principales.') },
    ],
    example: L('Northern Fire and Ice states two hazards that northern communities cannot observe at the scale they need (wildfire burn scars and river and lake ice) and names eight stakeholders, among them the governance bodies of the site communities, who decide which of their sites are observed.',
      'Northern Fire and Ice énonce deux aléas que les communautés nordiques ne peuvent observer à l’échelle voulue (cicatrices d’incendie, glaces de rivière et de lac) et nomme huit parties prenantes, dont les instances de gouvernance des communautés, qui décident lesquels de leurs sites sont observés.'),
    mistakes: [
      L('Writing the solution into the problem.', 'Écrire la solution dans le problème.'),
      L('Objectives without a number or a date.', 'Des objectifs sans nombre ni échéance.'),
      L('Leaving out the regulator and the operator.', 'Oublier l’autorité de régulation et l’exploitant.'),
    ],
    book: '§4.1, §4.2, §4.3', videos: ['V-DES-03', 'V-SCDF-01', 'V-CRS-02'],
  },
  'w1.alternatives': {
    title: L('Compare ways of meeting the need', 'Comparer les façons de répondre au besoin'),
    why: L('A new satellite is the costliest answer. The team has to be able to say what it gives that existing data, aircraft or ground sensors do not.',
      'Un nouveau satellite est la réponse la plus coûteuse. L’équipe doit pouvoir dire ce qu’il apporte que les données existantes, l’avion ou les capteurs au sol n’apportent pas.'),
    produce: L('The alternative chosen, with the reason the runner-up lost.', 'L’option retenue, avec la raison pour laquelle la suivante a été écartée.'),
    done: L('One alternative is selected and its rationale names the objective the others fail.', 'Une option est choisie et sa justification nomme l’objectif que les autres ne tiennent pas.'),
    consider: [
      L('Which objective does each alternative fail, and by how much?', 'Quel objectif chaque option manque-t-elle, et de combien ?'),
      L('The order shown on the cards comes from generic figures. Check them against your own objectives before you trust it.', 'L’ordre affiché sur les cartes vient de chiffres génériques. Confrontez-les à vos objectifs avant de vous y fier.'),
      L('Could a hybrid (existing data plus a small new element) meet the need?', 'Une solution hybride (données existantes et petit élément nouveau) répondrait-elle au besoin ?'),
    ],
    steps: [
      { text: L('Open the mission trade and read each alternative against your objectives.', 'Ouvrez le compromis de mission et lisez chaque option au regard de vos objectifs.'), go: 'task' },
      { text: L('Record the decision with the runner-up and why it lost.', 'Consignez la décision avec l’option suivante et la raison de son rejet.') },
    ],
    example: L('For Northern Fire and Ice, free Sentinel-2 and Landsat data exist but cannot be tasked by the communities; that gap is the stated reason for a dedicated spacecraft.',
      'Pour Northern Fire and Ice, les données gratuites de Sentinel-2 et de Landsat existent mais les communautés ne peuvent pas les programmer ; cet écart est la raison donnée pour un satellite dédié.'),
    mistakes: [
      L('Choosing the satellite because the course is about satellites.', 'Choisir le satellite parce que le cours porte sur les satellites.'),
      L('A rationale that praises the winner and says nothing of the others.', 'Une justification qui vante l’option retenue sans rien dire des autres.'),
    ],
    book: '§4.5, §4.6, §4.7', videos: ['V-DES-03'],
  },
  'w1.create': {
    title: L('Create the mission with its starting architecture', 'Créer la mission avec son architecture de départ'),
    why: L('The starting architecture fixes the segments the class will define in week 2. Spacecraft class, orbit type and launch approach can be chosen now and changed later; everything else waits for its own task.',
      'L’architecture de départ fixe les segments que la classe définira en semaine 2. La classe du satellite, le type d’orbite et l’approche de lancement se choisissent maintenant et se modifient ensuite ; le reste attend sa propre tâche.'),
    produce: L('A mission with its segments, and three first choices with their reasons.', 'Une mission avec ses segments, et trois premiers choix avec leurs raisons.'),
    done: L('The mission exists and the three choices are in your decision log.', 'La mission existe et les trois choix figurent dans votre journal des décisions.'),
    consider: [
      L('Which spacecraft class can carry a payload that meets the primary objective?', 'Quelle classe de satellite peut emporter une charge utile qui tient l’objectif principal ?'),
      L('Does the need call for a fixed local time of observation (sun-synchronous) or for frequent passes over one latitude band?', 'Le besoin demande-t-il une heure locale d’observation fixe (héliosynchrone) ou des passages fréquents sur une bande de latitude ?'),
      L('A rideshare launch is cheap and gives little say over the orbit.', 'Un lancement partagé coûte peu et laisse peu de prise sur l’orbite.'),
    ],
    steps: [{ text: L('Review the segments created and rename or remove any that does not fit.', 'Passez en revue les segments créés ; renommez ou retirez ceux qui ne conviennent pas.'), go: 'task' }],
    mistakes: [L('Treating the values offered on the page as decided.', 'Tenir les valeurs proposées sur la page pour acquises.')],
    book: '§7.3, §8.1, §12.1', videos: ['V-SCDF-08', 'V-DES-05'],
  },

  // ─── week 2 ────────────────────────────────────────────────────────────────
  'w2.needs': {
    title: L('Write the needs of your stakeholder group', 'Rédiger les besoins de votre groupe de parties prenantes'),
    why: L('Requirements are derived from needs. A need that nobody wrote down cannot be traded, and the design will ignore it.',
      'Les exigences découlent des besoins. Un besoin que personne n’a écrit ne peut pas être arbitré, et la conception l’ignorera.'),
    produce: L('The needs of your group, each with a measure and a priority.', 'Les besoins de votre groupe, chacun avec une mesure et une priorité.'),
    done: L('Every stakeholder group has at least one need, and each need has a measure.', 'Chaque groupe de parties prenantes a au moins un besoin, et chaque besoin a une mesure.'),
    consider: [
      L('Speak as the stakeholder: what do they need to be able to do, by when, how well?', 'Parlez comme la partie prenante : que doit-elle pouvoir faire, pour quand, avec quelle qualité ?'),
      L('A need says what, a requirement says how well the system does it. Keep the spacecraft out of the sentence.', 'Un besoin dit quoi ; une exigence dit avec quelle performance le système le fait. Laissez le satellite hors de la phrase.'),
      L('Which three needs would your group refuse to give up?', 'Quels sont les trois besoins auxquels votre groupe refuserait de renoncer ?'),
    ],
    steps: [
      { text: L('Open Requirements and show the level "Stakeholder need".', 'Ouvrez Exigences et affichez le niveau « Besoin de partie prenante ».'), go: 'task' },
      { text: L('Add one need per sentence. Put the measure in the rationale.', 'Ajoutez un besoin par phrase. Placez la mesure dans la justification.') },
      { text: L('Check the whole need in Traceability › Mission need.', 'Vérifiez l’ensemble du besoin dans Traçabilité › Besoin de mission.'), go: { level: 0, panel: 'trace' } },
    ],
    example: L('The Northern Fire and Ice operations team needs "a ground network that returns at least 13 MB of compressed science products per day". The measure is in the need, and no antenna is named.',
      'L’équipe d’exploitation de Northern Fire and Ice a besoin d’« un réseau sol qui rapatrie au moins 13 Mo de produits scientifiques compressés par jour ». La mesure est dans le besoin, et aucune antenne n’est nommée.'),
    mistakes: [
      L('"The satellite shall…" in a need.', '« Le satellite doit… » dans un besoin.'),
      L('The same need typed by five people. Read the list before you add.', 'Le même besoin saisi par cinq personnes. Lisez la liste avant d’ajouter.'),
      L('A need with an adjective in place of a number ("fast", "high resolution").', 'Un besoin avec un adjectif à la place d’un nombre (« rapide », « haute résolution »).'),
    ],
    book: '§4.2, §4.3, §5.2', videos: ['V-DES-03', 'V-DES-04', 'V-SCDF-01'],
  },
  'w2.needs.review': {
    title: L('Merge and rank the needs as a class', 'Fusionner et classer les besoins en classe'),
    why: L('Stakeholders want things that cannot all be had. The ranking made now is what the trades of the next weeks will be weighed against.',
      'Les parties prenantes veulent des choses qui ne peuvent pas toutes être obtenues. Le classement fait maintenant sert de référence aux compromis des semaines suivantes.'),
    produce: L('One list of needs without duplicates, with the must-have needs marked and the conflicts between groups written down.',
      'Une liste de besoins sans doublons, avec les besoins indispensables marqués et les conflits entre groupes consignés.'),
    done: L('The class has agreed the list; you close this task and record which needs are primary and why.', 'La classe a approuvé la liste ; vous clôturez cette tâche et consignez quels besoins sont principaux et pourquoi.'),
    consider: [
      L('Where do two groups ask for opposite things? Write the conflict down; do not settle it by deleting one side.', 'Où deux groupes demandent-ils des choses opposées ? Consignez le conflit ; ne le réglez pas en supprimant un des côtés.'),
      L('Read another group’s must-have list and object to one item.', 'Lisez la liste des indispensables d’un autre groupe et contestez-en un.'),
    ],
    steps: [
      { text: L('Merge duplicates and set the priority of each need.', 'Fusionnez les doublons et fixez la priorité de chaque besoin.'), go: 'task' },
      { text: L('Record the decision on primary stakeholders and objectives.', 'Consignez la décision sur les parties prenantes et objectifs principaux.') },
      { text: L('Close the task once the class agrees.', 'Clôturez la tâche une fois la classe d’accord.') },
    ],
    example: L('In Northern Fire and Ice the science team asks for about 60 m imagery cross-calibrated against Sentinel-2, while the communities ask for control over which sites are observed. Both are kept, and the second becomes a rule on tasking.',
      'Dans Northern Fire and Ice, l’équipe scientifique demande une imagerie d’environ 60 m étalonnée par rapport à Sentinel-2, et les communautés demandent de décider quels sites sont observés. Les deux sont conservés, et le second devient une règle de programmation.'),
    mistakes: [L('Every need marked must-have.', 'Tous les besoins marqués indispensables.'), L('A ranking with no reason recorded.', 'Un classement sans raison consignée.')],
    book: '§4.2, §4.5', videos: ['V-SCDF-01'],
  },
  'w2.blocks': {
    title: L('Say what the mission and each segment must do', 'Dire ce que la mission et chaque segment doivent faire'),
    why: L('The segments are defined once, together, because no subteam owns the ground, launch or user segments afterwards.',
      'Les segments se définissent une fois, ensemble, car aucune sous-équipe ne possède ensuite les segments sol, lancement ou utilisateurs.'),
    produce: L('A description of each segment: what it does for the mission and what it exchanges with the others.', 'Une description de chaque segment : ce qu’il fait pour la mission et ce qu’il échange avec les autres.'),
    done: L('Every segment block carries a description.', 'Chaque bloc de segment porte une description.'),
    consider: [
      L('Which need does each segment serve? A segment that serves none may not belong.', 'À quel besoin répond chaque segment ? Un segment qui ne répond à aucun n’a peut-être pas sa place.'),
      L('What crosses each boundary: commands, data, power, people?', 'Qu’est-ce qui franchit chaque frontière : commandes, données, énergie, personnes ?'),
    ],
    steps: [
      { text: L('Double-click the Mission block to see its segments. Double-click a segment to go inside it.', 'Double-cliquez sur le bloc Mission pour voir ses segments. Double-cliquez sur un segment pour y entrer.'), go: 'task' },
      { text: L('Write a description on each segment block.', 'Rédigez une description sur chaque bloc de segment.') },
    ],
    example: L('Northern Fire and Ice keeps a user segment because community governance bodies choose sites and receive products: that exchange is a mission function.',
      'Northern Fire and Ice conserve un segment utilisateurs parce que les instances communautaires choisissent les sites et reçoivent les produits : cet échange est une fonction de la mission.'),
    mistakes: [L('Describing the hardware and leaving out what it is for.', 'Décrire le matériel sans dire à quoi il sert.')],
    book: '§8.1, §6.1', videos: ['V-DES-06'],
  },
  'w2.payload': {
    title: L('Say what the payload must see', 'Dire ce que la charge utile doit voir'),
    why: L('Resolution, swath and spectral bands drive the orbit, the pointing and the data volume. Mission analysis cannot trade orbits until these exist.',
      'La résolution, la fauchée et les bandes spectrales déterminent l’orbite, le pointage et le volume de données. L’analyse de mission ne peut pas comparer d’orbites sans elles.'),
    produce: L('The payload performance the primary objective demands, confirmed as the team’s.', 'Les performances de charge utile qu’exige l’objectif principal, confirmées comme celles de l’équipe.'),
    done: L('Payload performance is entered and you have confirmed it under Analyses.', 'Les performances de la charge utile sont saisies et vous les avez confirmées dans Analyses.'),
    consider: [
      L('What is the smallest thing the users must tell apart on the ground?', 'Quel est le plus petit objet que les utilisateurs doivent distinguer au sol ?'),
      L('How wide an area must one pass cover, and how often must a site be seen again?', 'Quelle largeur un passage doit-il couvrir, et à quelle fréquence un site doit-il être revu ?'),
      L('Which wavelengths carry the signal the science needs?', 'Quelles longueurs d’onde portent le signal dont la science a besoin ?'),
    ],
    steps: [
      { text: L('Edit the payload in Traceability › Mission need: resolution, swath, bands, pointing.', 'Modifiez la charge utile dans Traçabilité › Besoin de mission : résolution, fauchée, bandes, pointage.'), go: 'task' },
      { text: L('Confirm "Payload performance" in the inputs of the Physics analysis.', 'Confirmez « Performances de la charge utile » dans les entrées de l’analyse Physique.'), go: { level: 0, panel: 'analyses', section: 'physics' } },
    ],
    example: L('Northern Fire and Ice chose two bands (near 865 nm and 1610 nm) at about 60 m, because the burn and ice indices need both and Sentinel-2 offers the same bands for cross-calibration.',
      'Northern Fire and Ice a retenu deux bandes (vers 865 nm et 1610 nm) à environ 60 m, car les indices de brûlis et de glace exigent les deux et Sentinel-2 offre les mêmes bandes pour l’étalonnage croisé.'),
    mistakes: [L('Copying a camera datasheet before the need is stated.', 'Recopier la fiche d’une caméra avant d’avoir énoncé le besoin.')],
    book: '§4.3, §7.4', videos: ['V-SEAT-04', 'V-DES-05'],
  },
  'w2.modes': {
    title: L('Name the modes of the mission', 'Nommer les modes de la mission'),
    why: L('Power, data and thermal budgets are computed per mode. Until the modes are named by the team, the tool has only generic ones to offer.',
      'Les bilans de puissance, de données et thermique se calculent par mode. Tant que l’équipe n’a pas nommé les modes, l’outil n’a que des modes génériques à proposer.'),
    produce: L('The operating modes with what is on in each, and the conditions to enter and leave them.', 'Les modes de fonctionnement avec ce qui est allumé dans chacun, et les conditions d’entrée et de sortie.'),
    done: L('At least three modes exist and the mode set is confirmed as the team’s.', 'Au moins trois modes existent et l’ensemble des modes est confirmé comme celui de l’équipe.'),
    consider: [
      L('What does the spacecraft do in sunlight, in eclipse, over a station, and when something has gone wrong?', 'Que fait le satellite au soleil, en éclipse, au-dessus d’une station, et quand quelque chose a mal tourné ?'),
      L('Which equipment must never be on together?', 'Quels équipements ne doivent jamais être allumés ensemble ?'),
      L('How long in each orbit does each mode last?', 'Combien de temps dure chaque mode sur une orbite ?'),
    ],
    steps: [
      { text: L('Open Modes › Mode machine and add your modes, or take the proposed set and edit it.', 'Ouvrez Modes › Machine de modes et ajoutez vos modes, ou prenez l’ensemble proposé et modifiez-le.'), go: 'task' },
      { text: L('Confirm "Operating modes" in the inputs of the mission simulation.', 'Confirmez « Modes de fonctionnement » dans les entrées de la simulation de mission.'), go: { level: 0, panel: 'analyses', section: 'mission_simulation' } },
    ],
    mistakes: [L('No safe mode.', 'Pas de mode de survie.'), L('Modes named after equipment ("camera on") instead of what the mission is doing.', 'Des modes nommés d’après l’équipement (« caméra allumée ») au lieu de ce que fait la mission.')],
    book: '§4.8, §18.2', videos: ['V-SCDF-19', 'V-SEAT-03'],
  },
  'w2.requirements': {
    title: L('Turn needs into mission requirements', 'Transformer les besoins en exigences de mission'),
    why: L('A requirement is what the design will be verified against. Each must trace to a need, or it is somebody’s preference.',
      'Une exigence est ce contre quoi la conception sera vérifiée. Chacune doit remonter à un besoin, sinon c’est la préférence de quelqu’un.'),
    produce: L('Mission requirements, each traced to a need, with a threshold and a verification method; the design life and the mass limit confirmed.',
      'Des exigences de mission, chacune reliée à un besoin, avec un seuil et une méthode de vérification ; la durée de vie et la limite de masse confirmées.'),
    done: L('Every need has at least one mission requirement, each requirement has a verification method, and design life and mass limit are confirmed.',
      'Chaque besoin a au moins une exigence de mission, chaque exigence a une méthode de vérification, et la durée de vie et la limite de masse sont confirmées.'),
    consider: [
      L('What number would make the stakeholder say the need is met?', 'Quel nombre ferait dire à la partie prenante que le besoin est satisfait ?'),
      L('How will you show it is met: analysis, test, inspection, review?', 'Comment montrerez-vous qu’elle est satisfaite : analyse, essai, inspection, revue ?'),
      L('Where does the mass limit come from? A deployer standard and a launch contract give different answers.', 'D’où vient la limite de masse ? Une norme de déployeur et un contrat de lancement donnent des réponses différentes.'),
    ],
    steps: [
      { text: L('In Requirements, select a need and use "flow ↓" to derive a mission requirement from it.', 'Dans Exigences, sélectionnez un besoin et utilisez « dériver ↓ » pour en tirer une exigence de mission.'), go: 'task' },
      { text: L('Run the SMART check and rewrite what it flags.', 'Lancez le contrôle SMART et reformulez ce qu’il signale.') },
      { text: L('Confirm "Design life" and "Mass limit" in the inputs of the design loop.', 'Confirmez « Durée de vie de conception » et « Limite de masse » dans les entrées de la boucle de conception.'), go: { level: 0, panel: 'analyses', section: 'design_loop' } },
    ],
    example: L('From the regulator’s need, Northern Fire and Ice derives "disposal within 5 years with at least 90 % probability": a threshold, a probability, and analysis as the method.',
      'Du besoin de l’autorité, Northern Fire and Ice tire « désorbitation en moins de 5 ans avec une probabilité d’au moins 90 % » : un seuil, une probabilité, et l’analyse comme méthode.'),
    mistakes: [
      L('Two requirements in one sentence joined by "and".', 'Deux exigences dans une phrase reliées par « et ».'),
      L('A requirement with no parent need.', 'Une exigence sans besoin parent.'),
      L('"TBD" with no owner and no date.', '« À définir » sans responsable ni date.'),
    ],
    book: '§5.2, §5.3, §5.4, §5.5', videos: ['V-DES-04', 'V-SCDF-04', 'V-SCDF-12'],
  },
  'w2.orbit': {
    title: L('Trade the operational orbit', 'Arbitrer l’orbite opérationnelle'),
    why: L('The orbit sets what the payload sees, how long the eclipse lasts, how much contact time the stations give and how long the spacecraft stays up after the mission. Four roles each hold one of those numbers.',
      'L’orbite fixe ce que voit la charge utile, la durée de l’éclipse, le temps de contact offert par les stations et la durée de vie en orbite après la mission. Quatre rôles détiennent chacun un de ces nombres.'),
    produce: L('A trade with the candidates the team chose to compare, criteria with weights, a decision and its rationale; then the orbit applied to the mission.',
      'Un compromis avec les candidates que l’équipe a choisi de comparer, des critères pondérés, une décision et sa justification ; puis l’orbite appliquée à la mission.'),
    done: L('The orbit trade is decided with a rationale, and the mission orbit is confirmed by Mission analysis.', 'Le compromis d’orbite est décidé avec une justification, et l’orbite de la mission est confirmée par l’analyse de mission.'),
    consider: [
      L('Payload: which altitudes give the resolution and swath the need asks for?', 'Charge utile : quelles altitudes donnent la résolution et la fauchée demandées par le besoin ?'),
      L('Power: how long is the longest eclipse, and does the local time change it?', 'Puissance : combien dure la plus longue éclipse, et l’heure locale la modifie-t-elle ?'),
      L('Communications: how many minutes of contact per day over the stations you can afford?', 'Communications : combien de minutes de contact par jour au-dessus des stations que vous pouvez vous offrir ?'),
      L('Disposal: does the spacecraft come down within the rule without help?', 'Fin de vie : le satellite retombe-t-il dans le délai réglementaire sans aide ?'),
      L('The score in the table weighs these with generic weights. Set your own criteria and weights in the trade before you read a winner.', 'Le score du tableau pondère ces éléments avec des poids génériques. Fixez vos critères et vos poids dans le compromis avant de lire un gagnant.'),
    ],
    steps: [
      { text: L('Evaluate the orbit options, then tick the candidates your team wants to compare (a subset).', 'Évaluez les options d’orbite, puis cochez les candidates que votre équipe veut comparer (un sous-ensemble).'), go: 'task' },
      { text: L('"Compare these in a trade" makes the trade from your selection. Write the criteria, their sources and weights; then score.', '« Comparer dans un compromis » crée le compromis à partir de votre sélection. Écrivez les critères, leurs sources et leurs poids ; puis notez.') },
      { text: L('Decide in the trade, with the reason the runner-up lost. Apply the chosen orbit.', 'Décidez dans le compromis, avec la raison du rejet de la suivante. Appliquez l’orbite choisie.') },
      { text: L('Each person records whether they agree with the result, and why.', 'Chacun consigne son accord ou son désaccord avec le résultat, et pourquoi.') },
    ],
    example: L('Northern Fire and Ice compared six candidates, from 420 km at 51.6° to 590 km sun-synchronous at several local times, on eight criteria including illumination at overpass and disposal without the sail. It kept 590 km and wrote 550 to 600 km into the launch request because the second candidate scored within 0.05.',
      'Northern Fire and Ice a comparé six candidates, de 420 km à 51,6° jusqu’à 590 km héliosynchrone à plusieurs heures locales, sur huit critères dont l’éclairement au passage et la désorbitation sans la voile. L’équipe a gardé 590 km et inscrit 550 à 600 km dans la demande de lancement, la deuxième candidate étant à moins de 0,05.'),
    mistakes: [
      L('Pressing Apply on rank 1 without a trade.', 'Appuyer sur Appliquer au rang 1 sans compromis.'),
      L('Weights chosen after seeing the scores.', 'Des poids choisis après avoir vu les notes.'),
      L('Comparing candidates that differ in altitude only, when local time or inclination is the open question.', 'Comparer des candidates qui ne diffèrent que par l’altitude, alors que l’heure locale ou l’inclinaison est la question ouverte.'),
    ],
    book: '§7.3, §7.4, §7.5, §4.5', videos: ['V-DES-05', 'V-SCDF-10', 'V-SCDF-24'],
  },
  'w2.trade': {
    title: L('Run a simple trade study of your own', 'Mener une étude de compromis simple'),
    why: L('A trade makes the reasons for a choice visible to people who were not in the room. It is the form every later design decision takes.',
      'Un compromis rend les raisons d’un choix visibles pour ceux qui n’étaient pas présents. C’est la forme que prend chaque décision de conception ultérieure.'),
    produce: L('One decided trade at mission level: options, criteria tied to a need or a requirement, weights, scores, decision, rationale.',
      'Un compromis décidé au niveau mission : options, critères reliés à un besoin ou à une exigence, poids, notes, décision, justification.'),
    done: L('A trade other than the orbit trade is decided with a rationale.', 'Un compromis autre que celui de l’orbite est décidé avec une justification.'),
    consider: [
      L('Pick a choice that is open and matters: launch approach, one spacecraft or several, how data reaches the users.', 'Prenez un choix ouvert et qui compte : approche de lancement, un satellite ou plusieurs, acheminement des données vers les utilisateurs.'),
      L('Each criterion should trace to a need. If it does not, ask why it is there.', 'Chaque critère devrait remonter à un besoin. Sinon, demandez-vous pourquoi il est là.'),
      L('Would the result change if one weight moved by 20 %?', 'Le résultat changerait-il si un poids variait de 20 % ?'),
    ],
    steps: [
      { text: L('Decide › Trade studies › New trade. Name the options yourselves.', 'Décider › Études de compromis › Nouveau compromis. Nommez vous-mêmes les options.'), go: 'task' },
      { text: L('Set the weights before scoring. Score, read the sensitivity, decide.', 'Fixez les poids avant de noter. Notez, lisez la sensibilité, décidez.') },
    ],
    example: L('Northern Fire and Ice traded four launch approaches on six criteria and kept the rideshare, noting that the ranking rests on assumed prices and must be re-run once two quotes are in.',
      'Northern Fire and Ice a comparé quatre approches de lancement sur six critères et gardé le lancement partagé, en notant que le classement repose sur des prix supposés et doit être refait une fois deux devis reçus.'),
    mistakes: [L('Criteria that all favour one option.', 'Des critères qui favorisent tous la même option.'), L('A decision that differs from the winner with no reason given.', 'Une décision différente du gagnant sans raison donnée.')],
    book: '§4.5, §4.7', videos: ['V-SCDF-10', 'V-SCDF-24'],
  },
  'w2.ground': {
    title: L('Define the ground segment together', 'Définir ensemble le segment sol'),
    why: L('Stations decide how much data comes down and how soon. No subteam owns them later, so the class chooses now.',
      'Les stations déterminent le volume de données rapatrié et le délai. Aucune sous-équipe ne les possède ensuite ; la classe choisit donc maintenant.'),
    produce: L('The stations selected, with the contact time they give on the chosen orbit, and the reason for the network.',
      'Les stations retenues, avec le temps de contact qu’elles offrent sur l’orbite choisie, et la raison du choix du réseau.'),
    done: L('At least one station is selected and the selection is confirmed as the team’s.', 'Au moins une station est sélectionnée et la sélection est confirmée comme celle de l’équipe.'),
    consider: [
      L('High-latitude stations see a polar orbit on almost every pass. What do they cost, and who operates them?', 'Les stations de haute latitude voient une orbite polaire à presque chaque passage. Que coûtent-elles, et qui les exploite ?'),
      L('How many minutes per day does the data need, at the rate Communications can offer?', 'De combien de minutes par jour les données ont-elles besoin, au débit que les communications peuvent offrir ?'),
      L('Which stakeholder needs the data fastest?', 'Quelle partie prenante a besoin des données le plus vite ?'),
    ],
    steps: [
      { text: L('Open the Ground Segment block, then Analyses › Ground segment. Add stations from the catalogue.', 'Ouvrez le bloc Segment sol, puis Analyses › Segment sol. Ajoutez des stations du catalogue.'), go: 'task' },
      { text: L('Confirm "Ground stations selected", run the analysis and read contact time against data generated.', 'Confirmez « Stations sol retenues », lancez l’analyse et lisez le temps de contact au regard des données produites.') },
      { text: L('Record the network decision.', 'Consignez la décision sur le réseau.') },
    ],
    example: L('Northern Fire and Ice uses four stations of a UHF network at 38.4 kbit/s down. Its need of 13 MB per day delivered set how many stations were required.',
      'Northern Fire and Ice utilise quatre stations d’un réseau UHF à 38,4 kbit/s en descente. Son besoin de 13 Mo livrés par jour a fixé le nombre de stations nécessaires.'),
    mistakes: [L('Choosing the largest dish in the catalogue for a UHF link.', 'Choisir la plus grande antenne du catalogue pour une liaison UHF.'), L('Counting passes below the minimum elevation.', 'Compter les passages sous l’élévation minimale.')],
    book: '§17.1, §17.2, §11.7', videos: ['V-SCDF-11', 'V-SEAT-03'],
  },
  'w2.segments': {
    title: L('Define the launch, user and operations segments', 'Définir les segments lancement, utilisateurs et exploitation'),
    why: L('These segments carry needs of their own (who operates, who receives products, what the launcher imposes) and feed requirements to the spacecraft.',
      'Ces segments portent leurs propres besoins (qui exploite, qui reçoit les produits, ce qu’impose le lanceur) et alimentent les exigences du satellite.'),
    produce: L('Each non-space segment described, with at least one requirement or child block.', 'Chaque segment non spatial décrit, avec au moins une exigence ou un bloc enfant.'),
    done: L('Every non-space segment has a description and something inside it.', 'Chaque segment non spatial a une description et un contenu.'),
    consider: [
      L('Launch: which constraints does the launcher put on mass, size, orbit and schedule?', 'Lancement : quelles contraintes le lanceur impose-t-il sur la masse, les dimensions, l’orbite et le calendrier ?'),
      L('Users: in what form and how fast do products reach them?', 'Utilisateurs : sous quelle forme et dans quel délai les produits leur parviennent-ils ?'),
      L('Operations: who is on console, for how many hours a week?', 'Exploitation : qui est en poste, combien d’heures par semaine ?'),
    ],
    steps: [
      { text: L('Open each segment block, describe it, and add what it contains.', 'Ouvrez chaque bloc de segment, décrivez-le et ajoutez ce qu’il contient.'), go: 'task' },
      { text: L('Add the requirements that follow from the must-have needs.', 'Ajoutez les exigences qui découlent des besoins indispensables.'), go: { level: 1, panel: 'requirements' } },
    ],
    mistakes: [L('Leaving the user segment empty because "users are not engineering".', 'Laisser le segment utilisateurs vide parce que « les utilisateurs ne relèvent pas de l’ingénierie ».')],
    book: '§8.1, §3.5, §18.1', videos: ['V-DES-06'],
  },
  log: {
    title: L('Check and download your decision log', 'Vérifier et télécharger votre journal des décisions'),
    why: L('The log is handed in every week and is the material for your portfolio. A choice with no reason recorded cannot be defended at the review.',
      'Le journal est remis chaque semaine et sert de matière à votre portfolio. Un choix sans raison consignée ne se défend pas à la revue.'),
    produce: L('Your log for this week, downloaded.', 'Votre journal de la semaine, téléchargé.'),
    done: L('Every entry written since the last download is in a downloaded file.', 'Toutes les entrées écrites depuis le dernier téléchargement figurent dans un fichier téléchargé.'),
    consider: [
      L('For each decision: is the runner-up named, and why it lost?', 'Pour chaque décision : la solution suivante est-elle nommée, avec la raison de son rejet ?'),
      L('Did you disagree with a team decision? Say so, with your reason.', 'Étiez-vous en désaccord avec une décision de l’équipe ? Dites-le, avec votre raison.'),
    ],
    steps: [
      { text: L('Seats › Decision log. Leave “Whose decisions” on Mine; check that From and To cover this week.', 'Postes › Journal des décisions. Laissez « Décisions de qui » sur Les miennes ; vérifiez que Du et Au couvrent la semaine.') },
      { text: L('Read each decision; fill “How you used AI for this decision” (or write “none”) and Save.', 'Relisez chaque décision ; remplissez « Comment vous avez utilisé l’IA pour cette décision » (ou écrivez « aucun ») et Enregistrer.') },
      { text: L('Download PDF. The file is already named ON27_W<week>_DL_<Family>_<Given>.pdf; upload it to Brightspace.', 'Télécharger le PDF. Le fichier porte déjà le nom ON27_W<semaine>_DL_<Nom>_<Prénom>.pdf ; déposez-le dans Brightspace.') },
    ],
    mistakes: [L('Entries that say what was chosen and not why.', 'Des entrées qui disent ce qui a été choisi sans dire pourquoi.')],
    book: '§4.7', videos: ['V-SCDF-25'],
  },

  // ─── weeks 3 and 4: subsystem roles (templates; {{sub}} is the role's subsystem) ─────────
  'w3.read': {
    title: L('Read what your subsystem must do', 'Lire ce que votre sous-système doit faire'),
    why: L('Your design answers requirements. If none reach your subsystem yet, the first job is to get them written with Systems.',
      'Votre conception répond à des exigences. Si aucune n’atteint encore votre sous-système, la première tâche est de les faire rédiger avec le rôle Systèmes.'),
    produce: L('The requirements on the {{sub}}, read and, where missing, written with a parent.', 'Les exigences portant sur {{sub}}, lues et, là où il en manque, rédigées avec un parent.'),
    done: L('The {{sub}} has at least one requirement that traces to a mission requirement.', 'Au moins une exigence porte sur {{sub}} et remonte à une exigence de mission.'),
    consider: [
      L('Which mission requirements does your subsystem serve?', 'Quelles exigences de mission votre sous-système sert-il ?'),
      L('Which requirement is missing? Write two, each traced to a need.', 'Quelle exigence manque ? Rédigez-en deux, chacune reliée à un besoin.'),
      L('Which numbers do you need from other roles before you can size anything?', 'De quels nombres d’autres rôles avez-vous besoin avant de pouvoir dimensionner quoi que ce soit ?'),
    ],
    steps: [
      { text: L('Open your subsystem block and its requirements (read-only tabs open with "Show everything").', 'Ouvrez le bloc de votre sous-système et ses exigences (les onglets en lecture seule s’ouvrent avec « Tout afficher »).'), go: 'task' },
      { text: L('Ask Systems to flow down what is missing, or propose the text yourself.', 'Demandez au rôle Systèmes de dériver ce qui manque, ou proposez vous-même le texte.') },
    ],
    mistakes: [L('Starting with a component catalogue.', 'Commencer par un catalogue de composants.')],
    book: '§5.4, §6.3', videos: ['V-SCDF-04', 'V-SCDF-12'],
  },
  'w3.numbers': {
    title: L('Put your own numbers in', 'Saisir vos propres valeurs'),
    why: L('Your block starts with no mass and no power. The budget, the mission simulation and the physics analysis wait for a number from your subteam.',
      'Votre bloc démarre sans masse ni puissance. Le bilan, la simulation de mission et l’analyse physique attendent un nombre de votre sous-équipe.'),
    produce: L('A first mass and power estimate for the {{sub}}, marked as an estimate, confirmed by your role.', 'Une première estimation de masse et de puissance pour {{sub}}, signalée comme estimation, confirmée par votre rôle.'),
    done: L('The estimate is confirmed as yours, or the offered default is accepted and logged.', 'L’estimation est confirmée comme la vôtre, ou la valeur par défaut proposée est acceptée et consignée.'),
    consider: [
      L('Where does your number come from: a similar mission, a datasheet, a fraction of dry mass from the book?', 'D’où vient votre nombre : une mission comparable, une fiche technique, une fraction de la masse sèche tirée du manuel ?'),
      L('How mature is it? The margin you carry depends on that.', 'Quelle est sa maturité ? La marge que vous portez en dépend.'),
      L('What would change if it were twice as heavy or drew twice the power?', 'Qu’est-ce qui changerait s’il pesait deux fois plus ou consommait deux fois plus ?'),
    ],
    steps: [
      { text: L('In Blocks at spacecraft level, click "no mass" and "no power" on your subsystem and enter your estimates.', 'Dans Blocs au niveau satellite, cliquez sur « sans masse » et « sans puissance » de votre sous-système et saisissez vos estimations.'), go: 'task' },
      { text: L('In Analyses, confirm your estimate in the inputs ("ours"), or accept the default if you have no better number yet.', 'Dans Analyses, confirmez votre estimation dans les entrées (« la nôtre »), ou acceptez la valeur par défaut si vous n’avez pas encore mieux.'), go: { level: 2, panel: 'analyses' } },
    ],
    mistakes: [L('Copying another team’s number because it "looks reasonable".', 'Recopier le nombre d’une autre équipe parce qu’il « semble raisonnable ».'), L('A number with no source in the log.', 'Un nombre sans source dans le journal.')],
    book: '§8.4, §12.5', videos: ['V-SCDF-02', 'V-SCDF-18'],
  },
  'w4.equipment': {
    title: L('Choose equipment', 'Choisir les équipements'),
    why: L('Catalogue items replace estimates with real mass, power, interfaces and cost. The choice is a small trade each time.',
      'Les articles du catalogue remplacent les estimations par des masses, puissances, interfaces et coûts réels. Chaque choix est un petit compromis.'),
    produce: L('The units of the {{sub}}, each chosen from at least two candidates, with the reason.', 'Les unités de {{sub}}, chacune choisie parmi au moins deux candidates, avec la raison.'),
    done: L('The {{sub}} has units under it.', 'Des unités figurent sous {{sub}}.'),
    consider: [
      L('Which requirement does each unit answer?', 'À quelle exigence répond chaque unité ?'),
      L('Compare at least two candidates on mass, power, heritage and cost.', 'Comparez au moins deux candidates sur la masse, la puissance, l’héritage de vol et le coût.'),
      L('Does it fit the interfaces already agreed (voltage, data bus, mounting)?', 'Est-elle compatible avec les interfaces déjà convenues (tension, bus de données, fixation) ?'),
    ],
    steps: [
      { text: L('Open your subsystem block (double-click), then Equipment. Use Compare on two or three candidates.', 'Ouvrez le bloc de votre sous-système (double-clic), puis Équipements. Utilisez Comparer sur deux ou trois candidates.'), go: 'task' },
      { text: L('Record the choice and what the runner-up would have cost or saved.', 'Consignez le choix et ce que la solution suivante aurait coûté ou économisé.') },
    ],
    example: L('For its battery, Northern Fire and Ice compared an 86 Wh pack with a 43 Wh one. A typical eclipse needs 1.7 Wh, so the smaller pack was kept and the mass and stack height it freed were given back to the budget.',
      'Pour sa batterie, Northern Fire and Ice a comparé un bloc de 86 Wh et un de 43 Wh. Une éclipse type demande 1,7 Wh ; le plus petit a donc été retenu, et la masse et la hauteur d’empilement libérées ont été rendues au bilan.'),
    mistakes: [L('Taking the first item in the list.', 'Prendre le premier article de la liste.'), L('Ignoring the data and power connectors.', 'Négliger les connecteurs de données et d’alimentation.')],
    book: '§13.1, §13.2, §13.3, §12.4', videos: ['V-SCDF-09'],
  },
  'w4.parts': {
    title: L('Look at every part of your subsystem', 'Examiner chaque partie de votre sous-système'),
    why: L('By the end of week 4 each element is sized, decided, or marked open with an owner and a date. An element nobody opened is a surprise at the review.',
      'À la fin de la semaine 4, chaque élément est dimensionné, décidé, ou marqué ouvert avec un responsable et une date. Un élément que personne n’a ouvert devient une surprise à la revue.'),
    produce: L('For each element of the {{sub}}: mass and power entered, or an open item with an owner and a date.', 'Pour chaque élément de {{sub}} : masse et puissance saisies, ou un point ouvert avec un responsable et une date.'),
    done: L('Every element is marked sized, decided, or open with an owner and a date.', 'Chaque élément est marqué dimensionné, décidé, ou ouvert avec un responsable et une date.'),
    consider: [
      L('Stop at one element and ask what would change if it were twice as heavy.', 'Arrêtez-vous sur un élément et demandez-vous ce qui changerait s’il pesait deux fois plus.'),
      L('Which element depends most on a number another role has not given you?', 'Quel élément dépend le plus d’un nombre qu’un autre rôle ne vous a pas donné ?'),
      L('What does each element need in each mode?', 'De quoi chaque élément a-t-il besoin dans chaque mode ?'),
    ],
    steps: [
      { text: L('Open each element in turn: parameters, power by mode, FDIR rows.', 'Ouvrez chaque élément à son tour : paramètres, puissance par mode, lignes FDIR.'), go: 'task' },
      { text: L('Mark each element in the coverage list below: sized, decided, or open with an owner and a date.', 'Marquez chaque élément dans la liste de couverture ci-dessous : dimensionné, décidé, ou ouvert avec un responsable et une date.') },
    ],
    mistakes: [L('Clicking through the elements without changing or questioning anything.', 'Parcourir les éléments sans rien modifier ni remettre en question.')],
    book: '§12.5, §13.3', videos: ['V-SCDF-20'],
  },
  'w4.interfaces': {
    title: L('Settle the interfaces with your neighbours', 'Arrêter les interfaces avec vos voisins'),
    why: L('Most design errors found at integration are interface errors. Each interface has two owners, and both must agree what crosses it.',
      'La plupart des erreurs de conception découvertes à l’intégration sont des erreurs d’interface. Chaque interface a deux responsables, et les deux doivent s’accorder sur ce qui la traverse.'),
    produce: L('Each suggested interface of the {{sub}} accepted, edited or rejected, with the other side’s agreement.', 'Chaque interface suggérée de {{sub}} acceptée, modifiée ou rejetée, avec l’accord de l’autre côté.'),
    done: L('Your subsystem has interfaces and none of them is still only suggested.', 'Votre sous-système a des interfaces et aucune n’est restée à l’état de suggestion.'),
    consider: [
      L('What crosses the interface: power (voltage, current), data (bus, rate), heat, force?', 'Qu’est-ce qui traverse l’interface : énergie (tension, courant), données (bus, débit), chaleur, efforts ?'),
      L('Which side sets the number, and which side has to live with it?', 'Quel côté fixe le nombre, et quel côté doit s’en accommoder ?'),
    ],
    steps: [
      { text: L('In Interfaces, review each suggested link of your subsystem with the role at the other end.', 'Dans Interfaces, passez en revue chaque liaison suggérée de votre sous-système avec le rôle situé à l’autre bout.'), go: 'task' },
      { text: L('Record which were accepted, edited or rejected, and why.', 'Consignez celles qui ont été acceptées, modifiées ou rejetées, et pourquoi.') },
    ],
    mistakes: [L('Accepting every suggestion in one go.', 'Accepter toutes les suggestions d’un coup.')],
    book: '§8.3, §13.5, §15.3', videos: ['V-SCDF-05', 'V-SCDF-20'],
  },
  'w4.asks': {
    title: L('Tell the other roles what you need from them', 'Dire aux autres rôles ce que vous attendez d’eux'),
    why: L('Your sizing rests on numbers other roles own. Asking in the tool leaves a record and puts the question on their task list.',
      'Votre dimensionnement repose sur des nombres que d’autres rôles possèdent. Demander dans l’outil laisse une trace et inscrit la question sur leur liste de tâches.'),
    produce: L('A proposal, an open item or a negotiation for each number you need changed, addressed to its owner.', 'Une proposition, un point ouvert ou une négociation pour chaque nombre que vous voulez voir changer, adressé à son responsable.'),
    done: L('You close the task when each request has been sent.', 'Vous clôturez la tâche quand chaque demande a été envoyée.'),
    consider: [
      L('Which single change by another role would help your subsystem most?', 'Quel changement unique chez un autre rôle aiderait le plus votre sous-système ?'),
      L('What does it cost them? Say it in the request.', 'Qu’est-ce que cela leur coûte ? Dites-le dans la demande.'),
      L('As reviewer of another subsystem: name one interface you think is unsettled and one number you do not believe.', 'En relecteur d’un autre sous-système : nommez une interface que vous jugez non arrêtée et un nombre auquel vous ne croyez pas.'),
    ],
    steps: [
      { text: L('Edit the value you want changed: the tool sends it to the owner for review. Or open a negotiation where several roles are concerned.', 'Modifiez la valeur que vous voulez voir changer : l’outil l’envoie à son responsable pour revue. Ou ouvrez une négociation quand plusieurs rôles sont concernés.'), go: 'task' },
    ],
    mistakes: [L('Asking in the corridor only.', 'Ne demander que dans le couloir.')],
    book: '§8.4, §15.3', videos: ['V-SCDF-18', 'V-SCDF-19'],
  },
  answers: {
    title: L('Answer what other roles sent you', 'Répondre à ce que les autres rôles vous ont envoyé'),
    why: L('A proposal waiting on you blocks someone else’s sizing. Their value does not enter the analyses until you accept it.',
      'Une proposition en attente chez vous bloque le dimensionnement de quelqu’un d’autre. Sa valeur n’entre dans les analyses qu’après votre acceptation.'),
    produce: L('Each change proposed on a value you own accepted, or rejected with a reason.', 'Chaque modification proposée sur une valeur que vous possédez acceptée, ou rejetée avec une raison.'),
    done: L('Nothing is waiting for your review.', 'Plus rien n’attend votre revue.'),
    consider: [
      L('What does accepting cost your subsystem, and what does rejecting cost theirs?', 'Que coûte l’acceptation à votre sous-système, et que coûte le rejet au leur ?'),
      L('Is there a third value both could live with? Propose it back.', 'Existe-t-il une troisième valeur acceptable pour les deux ? Proposez-la en retour.'),
    ],
    steps: [{ text: L('Open Roles › Review and answer each item.', 'Ouvrez Rôles › Revue et répondez à chaque élément.') }],
    mistakes: [L('Rejecting without a reason.', 'Rejeter sans raison.')],
    book: '§8.4', videos: ['V-SCDF-18'],
  },

  // architecture, per role
  'w3.arch:payload_lead': arch('payload',
    L('one instrument or several, which detector and optics, what is processed on board', 'un instrument ou plusieurs, quel détecteur et quelle optique, ce qui est traité à bord'),
    [L('Does one instrument cover every band the need asks for at the signal-to-noise required?', 'Un seul instrument couvre-t-il toutes les bandes demandées par le besoin avec le rapport signal sur bruit requis ?'),
      L('What do two instruments cost in mass, power, alignment and data?', 'Que coûtent deux instruments en masse, en puissance, en alignement et en données ?')],
    L('Northern Fire and Ice kept two cameras although one camera with a two-zone filter scored slightly higher, because that filter was a custom part at low readiness and put the two bands 8.6 s apart.',
      'Northern Fire and Ice a conservé deux caméras alors qu’une caméra à filtre bizone obtenait une note légèrement supérieure, car ce filtre était une pièce sur mesure de faible maturité et séparait les deux bandes de 8,6 s.'),
    '§4.3, §13.1', ['V-SEAT-04', 'V-SCDF-09']),
  'w3.arch:power_engineer': arch('power',
    L('body-mounted or deployable arrays, battery size, how the bus is regulated', 'panneaux fixes ou déployables, taille de la batterie, régulation du bus'),
    [L('Does a body-mounted array give enough power at end of life at the worst sun angle?', 'Des panneaux fixes fournissent-ils assez de puissance en fin de vie à l’angle solaire le plus défavorable ?'),
      L('What does a deployment mechanism add in risk, and what does sun-pointing take away from the payload?', 'Qu’ajoute un mécanisme de déploiement en risque, et que retire le pointage solaire à la charge utile ?')],
    L('Northern Fire and Ice found 3.98 W at end of life from body-mounted panels against 5.0 W needed with margin, so it chose deployable wings and accepted the deployment risk.',
      'Northern Fire and Ice a trouvé 3,98 W en fin de vie avec des panneaux fixes pour 5,0 W nécessaires avec marge ; l’équipe a donc choisi des ailes déployables et accepté le risque de déploiement.'),
    '§9.1, §9.2, §9.3', ['V-SEAT-05', 'V-DES-07']),
  'w3.arch:aocs_engineer': arch('aocs',
    L('which sensors and actuators meet the pointing need: magnetic only, wheels, a star tracker', 'quels capteurs et actionneurs tiennent le besoin de pointage : magnétique seul, roues, viseur d’étoiles'),
    [L('Is the driving need pointing accuracy, knowledge, or stability during an exposure?', 'Le besoin dimensionnant est-il la précision de pointage, la connaissance d’attitude, ou la stabilité pendant une pose ?'),
      L('What does the simplest architecture that meets it look like, and why is a simpler one not enough?', 'À quoi ressemble l’architecture la plus simple qui le tient, et pourquoi une plus simple ne suffit-elle pas ?')],
    L('Northern Fire and Ice needs 0.1° attitude knowledge for geolocation. A sun sensor with a magnetometer gives about 0.2° and nothing in eclipse, which is why a star tracker is in the design.',
      'Northern Fire and Ice a besoin d’une connaissance d’attitude de 0,1° pour la géolocalisation. Un capteur solaire avec un magnétomètre donne environ 0,2° et rien en éclipse, d’où la présence d’un viseur d’étoiles.'),
    '§10.1, §10.3, §10.4', ['V-SEAT-06', 'V-DES-09']),
  'w3.arch:comms_engineer': arch('ttc',
    L('frequency band and licence path, data rates, what the on-board computer stores and forwards', 'bande de fréquences et voie de licence, débits, ce que l’ordinateur de bord stocke et retransmet'),
    [L('Which band can the mission be licensed in, and how long does that take?', 'Dans quelle bande la mission peut-elle obtenir une licence, et en combien de temps ?'),
      L('Does the daily data volume fit the contact time at the rate the link closes at?', 'Le volume quotidien de données tient-il dans le temps de contact au débit auquel la liaison ferme ?')],
    L('Northern Fire and Ice downlinks at 401.5 MHz and 38.4 kbit/s on a non-amateur UHF network, then selects and compresses on board so that 13 MB per day of products fit the contact time.',
      'Northern Fire and Ice émet à 401,5 MHz et 38,4 kbit/s sur un réseau UHF non amateur, puis sélectionne et compresse à bord pour que 13 Mo de produits par jour tiennent dans le temps de contact.'),
    '§11.5, §11.9, §12.3, §2.7', ['V-SEAT-07', 'V-DES-10']),
  'w3.arch:thermal_engineer': arch('thermal',
    L('passive control with coatings and conduction, heaters, where the radiating surfaces are', 'contrôle passif par revêtements et conduction, réchauffeurs, emplacement des surfaces rayonnantes'),
    [L('Which unit has the narrowest allowed temperature range?', 'Quelle unité a la plage de température admissible la plus étroite ?'),
      L('What are the hot and cold cases: which mode, which orbit position?', 'Quels sont les cas chaud et froid : quel mode, quelle position sur l’orbite ?')],
    L('In Northern Fire and Ice the short-wave infrared camera must stay between 0 and 25 °C while the other camera tolerates −20 to 65 °C, so the narrow range of one unit drives the thermal design.',
      'Dans Northern Fire and Ice, la caméra infrarouge à ondes courtes doit rester entre 0 et 25 °C alors que l’autre caméra tolère de −20 à 65 °C ; la plage étroite d’une seule unité dimensionne donc la conception thermique.'),
    '§9.4', ['V-SEAT-08', 'V-DES-08']),
  'w3.arch:structures_engineer': arch('structure',
    L('form factor, how the units stack, where the centre of mass sits, what the deployer allows', 'facteur de forme, empilement des unités, position du centre de masse, ce qu’autorise le déployeur'),
    [L('Does everything fit the envelope with room for harness and tolerances?', 'Tout tient-il dans l’enveloppe en laissant de la place au harnais et aux tolérances ?'),
      L('Why not one size larger, or one smaller?', 'Pourquoi pas une taille au-dessus, ou une en dessous ?')],
    L('In Northern Fire and Ice the choice of a 23.5 mm battery over a 41 mm one was made partly for stack height: the volume margin was tighter than the mass margin.',
      'Dans Northern Fire and Ice, le choix d’une batterie de 23,5 mm plutôt que de 41 mm a été fait en partie pour la hauteur d’empilement : la marge de volume était plus serrée que la marge de masse.'),
    '§12.1, §3.5', ['V-SEAT-09', 'V-DES-14']),
  'w3.arch:propulsion_engineer': arch('propulsion',
    L('whether the mission needs propulsion at all, and how it meets the disposal rule: natural decay, a drag device, a thruster', 'si la mission a besoin de propulsion, et comment elle tient la règle de fin de vie : rentrée naturelle, dispositif de traînée, propulseur'),
    [L('How long does the spacecraft stay up after the mission at the chosen altitude, at low solar activity?', 'Combien de temps le satellite reste-t-il en orbite après la mission à l’altitude choisie, par faible activité solaire ?'),
      L('What must still work at end of life for the disposal to happen?', 'Qu’est-ce qui doit encore fonctionner en fin de vie pour que la désorbitation ait lieu ?')],
    L('Northern Fire and Ice carries a drag sail of about 2 m² and gives it its own timer and battery, so that disposal does not depend on the on-board computer still running.',
      'Northern Fire and Ice emporte une voile de traînée d’environ 2 m² dotée de sa propre minuterie et de sa propre batterie, pour que la désorbitation ne dépende pas du bon fonctionnement de l’ordinateur de bord.'),
    '§12.2, §7.5, §3.6', ['V-SEAT-10', 'V-DES-14']),

  // sizing, per role
  'w3.size:payload_lead': size('payload', 'ground_segment',
    L('the data the payload generates per day against what the ground segment can return', 'les données produites par la charge utile par jour au regard de ce que le segment sol peut rapatrier'),
    [L('How many images per day does the need ask for, and how large is each?', 'Combien d’images par jour le besoin demande-t-il, et de quelle taille ?'),
      L('What can be selected or compressed on board without losing the science?', 'Que peut-on sélectionner ou compresser à bord sans perdre la science ?')],
    '§11.9, §17.2', ['V-SCDF-11', 'V-SEAT-04']),
  'w3.size:power_engineer': size('power', 'mission_simulation',
    L('the array and battery against the load in every mode, through the longest eclipse', 'les panneaux et la batterie face à la charge dans chaque mode, pendant la plus longue éclipse'),
    [L('Is the energy balance per orbit positive in the worst season?', 'Le bilan d’énergie par orbite est-il positif à la pire saison ?'),
      L('How deep does the battery discharge, and how many cycles is that over the design life?', 'Jusqu’où la batterie se décharge-t-elle, et combien de cycles cela représente-t-il sur la durée de vie ?')],
    '§9.2, §9.3', ['V-DES-07', 'V-SCDF-02']),
  'w3.size:aocs_engineer': size('aocs', 'physics',
    L('the disturbance torques against the wheels, and the pointing estimate against the requirement', 'les couples perturbateurs face aux roues, et l’estimation de pointage face à l’exigence'),
    [L('Which disturbance dominates at your altitude?', 'Quelle perturbation domine à votre altitude ?'),
      L('How often must the wheels be unloaded, and with what?', 'À quelle fréquence faut-il désaturer les roues, et avec quoi ?')],
    '§10.2, §10.3, §10.5', ['V-DES-09']),
  'w3.size:comms_engineer': size('ttc', 'ground_segment',
    L('the link margin at the lowest elevation, and the data returned against the data generated', 'la marge de liaison à l’élévation la plus basse, et les données rapatriées au regard des données produites'),
    [L('Which term of the link budget are you least sure of?', 'De quel terme du bilan de liaison êtes-vous le moins sûr ?'),
      L('What margin do you accept, and why that number?', 'Quelle marge acceptez-vous, et pourquoi ce nombre ?')],
    '§11.1, §11.2, §11.8, §11.9', ['V-DES-10', 'V-SCDF-03']),
  'w3.size:thermal_engineer': size('thermal', 'physics',
    L('the hot and cold temperatures of each unit against its allowed range', 'les températures chaude et froide de chaque unité au regard de sa plage admissible'),
    [L('Which unit is closest to a limit, and in which case?', 'Quelle unité est la plus proche d’une limite, et dans quel cas ?'),
      L('Does a heater solve the cold case at a power the budget can carry?', 'Un réchauffeur règle-t-il le cas froid pour une puissance que le bilan peut porter ?')],
    '§9.4', ['V-DES-08']),
  'w3.size:structures_engineer': size('structure', 'physics',
    L('total mass, centre of mass and inertia against the deployer’s limits', 'la masse totale, le centre de masse et l’inertie au regard des limites du déployeur'),
    [L('How far is the centre of mass from the geometric centre, and what would move it back?', 'À quelle distance le centre de masse se trouve-t-il du centre géométrique, et qu’est-ce qui le ramènerait ?'),
      L('Which unit would you move first?', 'Quelle unité déplaceriez-vous en premier ?')],
    '§12.1, §12.5', ['V-DES-14']),
  'w3.size:propulsion_engineer': size('propulsion', 'physics',
    L('the velocity change the mission needs and the lifetime in orbit after the mission', 'l’incrément de vitesse nécessaire à la mission et la durée de vie en orbite après la mission'),
    [L('Does the disposal meet the rule at the lowest solar activity you should plan for?', 'La désorbitation tient-elle la règle pour la plus faible activité solaire à prévoir ?'),
      L('What does the disposal device cost the other subsystems in mass, volume and power?', 'Que coûte le dispositif de désorbitation aux autres sous-systèmes en masse, en volume et en puissance ?')],
    '§12.2, §7.5', ['V-DES-14']),

  // ─── weeks 3 and 4: system roles ──────────────────────────────────────────
  'w3.se.flowdown': {
    title: L('Flow requirements down to every subsystem', 'Dériver les exigences vers chaque sous-système'),
    why: L('A subteam with no requirement designs to its own taste. The flow-down is also where conflicts between requirements first show.',
      'Une sous-équipe sans exigence conçoit selon ses goûts. La dérivation est aussi l’endroit où les conflits entre exigences apparaissent en premier.'),
    produce: L('Each subsystem with requirements derived from mission requirements, and the method of the split written down.', 'Chaque sous-système doté d’exigences dérivées des exigences de mission, et la méthode de répartition consignée.'),
    done: L('Every subsystem has at least one requirement.', 'Chaque sous-système a au moins une exigence.'),
    consider: [
      L('Which mission requirement is shared by several subsystems, and how is it split between them?', 'Quelle exigence de mission est partagée par plusieurs sous-systèmes, et comment est-elle répartie ?'),
      L('Which requirement has no subsystem willing to own it?', 'Quelle exigence n’a aucun sous-système prêt à la porter ?'),
    ],
    steps: [
      { text: L('In Requirements, use "flow ↓" on each mission requirement and assign the child to a subsystem.', 'Dans Exigences, utilisez « dériver ↓ » sur chaque exigence de mission et affectez l’enfant à un sous-système.'), go: 'task' },
      { text: L('Walk the result with each subteam.', 'Parcourez le résultat avec chaque sous-équipe.') },
    ],
    mistakes: [L('Copying the parent text unchanged into the child.', 'Recopier le texte du parent tel quel dans l’enfant.')],
    book: '§5.4, §6.3', videos: ['V-SEAT-02', 'V-SCDF-12'],
  },
  'w3.se.budgets': {
    title: L('Share out the mass and power limits', 'Répartir les limites de masse et de puissance'),
    why: L('An allocation is a promise between Systems and a subteam. Without it each subteam designs to a limit of its own invention.',
      'Une allocation est un engagement entre le rôle Systèmes et une sous-équipe. Sans elle, chaque sous-équipe conçoit selon une limite de son invention.'),
    produce: L('An allocation per subsystem with the margin policy stated, proposed to the subteams for agreement.', 'Une allocation par sous-système avec la politique de marges énoncée, proposée aux sous-équipes pour accord.'),
    done: L('Every subsystem estimate is confirmed by its role and the allocation ledger has lines.', 'Chaque estimation de sous-système est confirmée par son rôle et le registre des allocations comporte des lignes.'),
    consider: [
      L('How much margin do you hold at system level, and how much does each subteam hold?', 'Quelle marge gardez-vous au niveau système, et quelle marge chaque sous-équipe garde-t-elle ?'),
      L('Which subsystem is most likely to grow?', 'Quel sous-système risque le plus de grossir ?'),
      L('The roll-up means nothing until each subteam has confirmed its own numbers.', 'Le cumul ne veut rien dire tant que chaque sous-équipe n’a pas confirmé ses propres valeurs.'),
    ],
    steps: [
      { text: L('In Budget, read the roll-up once the subteams have confirmed their estimates.', 'Dans Bilan, lisez le cumul une fois que les sous-équipes ont confirmé leurs estimations.'), go: 'task' },
      { text: L('"Propose from the roll-up" writes the ledger; each owner then agrees or disputes its line.', '« Proposer à partir du cumul » écrit le registre ; chaque responsable accepte ou conteste ensuite sa ligne.') },
    ],
    mistakes: [L('Allocating the whole limit and keeping no reserve.', 'Allouer toute la limite sans garder de réserve.')],
    book: '§8.4, §12.5', videos: ['V-SCDF-02', 'V-SCDF-18'],
  },
  'w3.ma.energy': {
    title: L('Fly the modes through a day', 'Dérouler les modes sur une journée'),
    why: L('The mission simulation shows whether the modes the team named can be sustained: energy in each orbit, data waiting on board.',
      'La simulation de mission montre si les modes nommés par l’équipe sont tenables : énergie sur chaque orbite, données en attente à bord.'),
    produce: L('A mode timeline that closes on energy and data, or the list of what must change for it to close.', 'Une chronologie des modes qui boucle en énergie et en données, ou la liste de ce qui doit changer pour qu’elle boucle.'),
    done: L('The mission simulation has run on inputs defined by the team.', 'La simulation de mission a tourné sur des entrées définies par l’équipe.'),
    consider: [
      L('Where in the orbit does the battery reach its lowest charge, and in which mode?', 'À quel endroit de l’orbite la batterie atteint-elle sa charge la plus basse, et dans quel mode ?'),
      L('Does data pile up on board from day to day?', 'Les données s’accumulent-elles à bord de jour en jour ?'),
      L('Which share of the orbit could imaging take before the balance turns negative?', 'Quelle part de l’orbite l’imagerie pourrait-elle prendre avant que le bilan devienne négatif ?'),
    ],
    steps: [
      { text: L('Check power by mode with Power and Thermal.', 'Vérifiez la puissance par mode avec les rôles Puissance et Thermique.'), go: 'task' },
      { text: L('Run the mission simulation; then make a second option with a different mode mix and compare.', 'Lancez la simulation de mission ; puis créez une deuxième option avec une autre répartition des modes et comparez.'), go: { level: 0, panel: 'analyses', section: 'mission_simulation' } },
    ],
    mistakes: [L('Reading only the average and missing the worst orbit.', 'Ne lire que la moyenne et manquer la pire orbite.')],
    book: '§18.2, §9.3, §17.4', videos: ['V-SCDF-19', 'V-SEAT-03'],
  },
  'w3.tl.plan': {
    title: L('Plan who decides what, and by when', 'Planifier qui décide quoi, et pour quand'),
    why: L('Subteams work in parallel for two weeks. The team leader keeps the list of decisions due at the review and sees which ones need several roles in the room.',
      'Les sous-équipes travaillent en parallèle pendant deux semaines. Le chef d’équipe tient la liste des décisions attendues à la revue et repère celles qui exigent plusieurs rôles autour de la table.'),
    produce: L('The decisions due before the PDR with an owner each, and the top risks with who carries them.', 'Les décisions attendues avant la PDR, chacune avec un responsable, et les principaux risques avec qui les porte.'),
    done: L('You close the task when each open decision has an owner and a date.', 'Vous clôturez la tâche quand chaque décision ouverte a un responsable et une date.'),
    consider: [
      L('Which decisions need two or more subteams together? Book that time now.', 'Quelles décisions demandent deux sous-équipes ou plus ensemble ? Réservez ce temps maintenant.'),
      L('Which risk would hurt most if it happened in week 5?', 'Quel risque ferait le plus de dégâts s’il se réalisait en semaine 5 ?'),
    ],
    steps: [
      { text: L('Open the logbook’s decision list by review and by role.', 'Ouvrez la liste des décisions du journal de bord, par revue et par rôle.') },
      { text: L('Walk the tables. Record the top risks and who owns each.', 'Faites le tour des tables. Consignez les principaux risques et leur responsable.'), go: 'task' },
    ],
    mistakes: [L('Doing a subteam’s design for it.', 'Faire la conception d’une sous-équipe à sa place.')],
    book: '§1.5, §15.1, §15.2, §16.5', videos: ['V-SEAT-01', 'V-SCDF-06'],
  },
  'w3.customer': {
    title: L('Answer the subteams as the customer', 'Répondre aux sous-équipes en tant que client'),
    why: L('Designers will find needs that conflict or cost too much. Only the customer can say which one gives way.',
      'Les concepteurs trouveront des besoins contradictoires ou trop coûteux. Seul le client peut dire lequel cède.'),
    produce: L('An answer to each question or requirement change the subteams raise, with the reason.', 'Une réponse à chaque question ou modification d’exigence soulevée par les sous-équipes, avec la raison.'),
    done: L('You close the task when no question from a subteam is left unanswered.', 'Vous clôturez la tâche quand aucune question d’une sous-équipe ne reste sans réponse.'),
    consider: [
      L('If a need is relaxed, which stakeholder loses, and would they accept it?', 'Si un besoin est assoupli, quelle partie prenante y perd, et l’accepterait-elle ?'),
    ],
    steps: [{ text: L('Read the requirement changes proposed and answer each.', 'Lisez les modifications d’exigences proposées et répondez à chacune.'), go: 'task' }],
    mistakes: [L('Agreeing to every relaxation.', 'Accepter tous les assouplissements.')],
    book: '§4.2, §5.4', videos: ['V-SCDF-04'],
  },
  'w3.cost': {
    title: L('Estimate the cost and its confidence', 'Estimer le coût et son niveau de confiance'),
    why: L('A design that meets every requirement and cannot be paid for does not meet the sponsor’s need.', 'Une conception qui tient toutes les exigences et ne peut pas être financée ne répond pas au besoin du commanditaire.'),
    produce: L('A cost estimate by work package with a stated confidence level.', 'Une estimation de coût par lot de travaux avec un niveau de confiance énoncé.'),
    done: L('The cost decision is in your log.', 'La décision sur le coût figure dans votre journal.'),
    consider: [
      L('Which three items carry most of the cost?', 'Quels sont les trois postes qui portent l’essentiel du coût ?'),
      L('How wide is the range, and what would narrow it?', 'Quelle est la largeur de la fourchette, et qu’est-ce qui la réduirait ?'),
    ],
    steps: [{ text: L('Open Budget › Cost, read the model with each subteam’s equipment, and record the estimate you will defend.', 'Ouvrez Bilan › Coût, lisez le modèle avec les équipements de chaque sous-équipe, et consignez l’estimation que vous défendrez.'), go: 'task' }],
    mistakes: [L('One number with no range.', 'Un seul nombre sans fourchette.')],
    book: '§16.1, §16.2, §16.4', videos: ['V-SEAT-11', 'V-DES-13'],
  },
  'w4.ma.ops': {
    title: L('Check contact time and the first days in orbit', 'Vérifier le temps de contact et les premiers jours en orbite'),
    why: L('The ground analysis ties the orbit, the stations and the link together. The first days after separation are when contact matters most.',
      'L’analyse du segment sol relie l’orbite, les stations et la liaison. Les premiers jours après la séparation sont ceux où le contact compte le plus.'),
    produce: L('Contact time per day and data returned against data generated, and the sequence of the first passes.', 'Le temps de contact par jour, les données rapatriées au regard des données produites, et la séquence des premiers passages.'),
    done: L('The ground segment analysis has run on stations the team selected.', 'L’analyse du segment sol a tourné sur des stations choisies par l’équipe.'),
    consider: [
      L('How long after separation is the first pass over one of your stations?', 'Combien de temps après la séparation a lieu le premier passage au-dessus d’une de vos stations ?'),
      L('What must happen on board before that pass with no command from the ground?', 'Que doit-il se passer à bord avant ce passage sans commande du sol ?'),
    ],
    steps: [
      { text: L('Run the ground segment analysis and read the passes per station.', 'Lancez l’analyse du segment sol et lisez les passages par station.'), go: 'task' },
      { text: L('Record the LEOP sequence with Communications and the team leader.', 'Consignez la séquence LEOP avec les rôles Communications et Chef d’équipe.') },
    ],
    mistakes: [L('Planning the first contact for a pass the antenna cannot yet point to.', 'Prévoir le premier contact sur un passage que l’antenne ne peut pas encore pointer.')],
    book: '§17.2, §17.4, §19.5', videos: ['V-SCDF-11'],
  },
  'w4.se.interfaces': {
    title: L('Review every interface between subsystems', 'Passer en revue chaque interface entre sous-systèmes'),
    why: L('Systems is the only role that sees both sides of every interface.', 'Le rôle Systèmes est le seul à voir les deux côtés de chaque interface.'),
    produce: L('The interface matrix with each link accepted by both sides, edited, or rejected.', 'La matrice des interfaces avec chaque liaison acceptée par les deux côtés, modifiée ou rejetée.'),
    done: L('Every subsystem has interfaces and none is still only suggested.', 'Chaque sous-système a des interfaces et aucune n’est restée à l’état de suggestion.'),
    consider: [
      L('Which interface has no agreed number on it yet?', 'Quelle interface n’a pas encore de nombre convenu ?'),
      L('Where do two subteams each believe the other owns the interface?', 'Où deux sous-équipes croient-elles chacune que l’autre possède l’interface ?'),
    ],
    steps: [{ text: L('In Interfaces, filter the suggested links and settle each with the two owners.', 'Dans Interfaces, filtrez les liaisons suggérées et réglez chacune avec ses deux responsables.'), go: 'task' }],
    mistakes: [L('Accepting on behalf of a subteam that was not asked.', 'Accepter au nom d’une sous-équipe qui n’a pas été consultée.')],
    book: '§8.3, §15.3', videos: ['V-SCDF-05'],
  },
  'w4.tl.coverage': {
    title: L('Collect the coverage of every subteam', 'Recueillir la couverture de chaque sous-équipe'),
    why: L('The class reports, per subteam, how many elements are done and how many are open. The open ones set the agenda of week 5.',
      'La classe rend compte, par sous-équipe, du nombre d’éléments traités et du nombre d’éléments ouverts. Les éléments ouverts fixent l’ordre du jour de la semaine 5.'),
    produce: L('A tally per subteam: elements sized, elements open with owner and date, and the open one that worries them most.', 'Un décompte par sous-équipe : éléments dimensionnés, éléments ouverts avec responsable et date, et celui qui l’inquiète le plus.'),
    done: L('Every subsystem has units and each unit carries mass and power.', 'Chaque sous-système a des unités et chaque unité porte une masse et une puissance.'),
    consider: [L('Which open element affects the most other subteams?', 'Quel élément ouvert touche le plus d’autres sous-équipes ?')],
    steps: [{ text: L('Read the subsystem blocks and the budget; ask one speaker per subteam for its tally.', 'Lisez les blocs de sous-systèmes et le bilan ; demandez son décompte à un porte-parole par sous-équipe.'), go: 'task' }],
    mistakes: [L('Counting an element as done because it was opened.', 'Compter un élément comme traité parce qu’il a été ouvert.')],
    book: '§12.5, §16.5', videos: ['V-SEAT-01'],
  },

  // ─── week 5 ────────────────────────────────────────────────────────────────
  'w5.conflicts': {
    title: L('Bring the conflicts between subsystems to the table', 'Mettre sur la table les conflits entre sous-systèmes'),
    why: L('Two weeks of parallel work leave numbers that do not agree. Each conflict has an owner of the number and roles that are affected; all of them are needed to settle it.',
      'Deux semaines de travail en parallèle laissent des nombres qui ne concordent pas. Chaque conflit a un responsable du nombre et des rôles touchés ; tous sont nécessaires pour le régler.'),
    produce: L('Each conflict resolved with its cost to each role stated, or given an owner and a date before the PDR.', 'Chaque conflit résolu avec son coût pour chaque rôle énoncé, ou doté d’un responsable et d’une date avant la PDR.'),
    done: L('No conflict is open after the analyses have run on the team’s inputs.', 'Aucun conflit n’est ouvert après le passage des analyses sur les entrées de l’équipe.'),
    consider: [
      L('For each option: what does it cost each role? A resolution with no cost to anyone has probably moved the problem.', 'Pour chaque option : que coûte-t-elle à chaque rôle ? Une résolution sans coût pour personne a sans doute déplacé le problème.'),
      L('Which three conflicts matter most to your subteam?', 'Quels sont les trois conflits qui comptent le plus pour votre sous-équipe ?'),
    ],
    steps: [
      { text: L('Re-run the analyses that are marked stale, then read Conflicts.', 'Relancez les analyses marquées périmées, puis lisez Conflits.'), go: 'task' },
      { text: L('For a conflict over a shared number, open a negotiation with the roles concerned.', 'Pour un conflit sur un nombre partagé, ouvrez une négociation avec les rôles concernés.'), go: { level: 2, panel: 'decide', section: 'negotiations' } },
      { text: L('The owner enters the resolution, with the names of those who agreed.', 'Le responsable saisit la résolution, avec les noms de ceux qui ont donné leur accord.') },
    ],
    example: L('Northern Fire and Ice settled its science volume against the downlink with Payload, Communications, Mission analysis and the Customer at one table: how many MB per day, at which compression, with which margin.',
      'Northern Fire and Ice a réglé son volume scientifique face à la liaison descendante avec les rôles Charge utile, Communications, Analyse de mission et le Client à une même table : combien de Mo par jour, à quelle compression, avec quelle marge.'),
    mistakes: [L('Pressing Resolve to clear the list.', 'Appuyer sur Résoudre pour vider la liste.'), L('Settling a conflict without the role that owns the number.', 'Régler un conflit sans le rôle qui possède le nombre.')],
    book: '§8.4, §12.5, §15.3', videos: ['V-SCDF-18', 'V-SCDF-19'],
  },
  'w5.negotiate': {
    title: L('Agree the shared numbers', 'S’accorder sur les nombres partagés'),
    why: L('A number owned by one role and constrained by others needs each of them to sign. A later change clears the signatures, so everyone knows it moved.',
      'Un nombre possédé par un rôle et contraint par d’autres exige la signature de chacun. Une modification ultérieure efface les signatures, et chacun sait ainsi qu’il a bougé.'),
    produce: L('Each negotiation signed by every role named in it, and every proposal sent to you answered.', 'Chaque négociation signée par tous les rôles qui y sont nommés, et chaque proposition reçue traitée.'),
    done: L('Every negotiation is agreed and nothing waits for your review.', 'Chaque négociation est conclue et plus rien n’attend votre revue.'),
    consider: [
      L('Which single design change would relieve the tightest budget?', 'Quel changement de conception unique soulagerait le bilan le plus tendu ?'),
      L('Who gives margin back, and what do they get for it?', 'Qui rend de la marge, et qu’obtient-il en échange ?'),
    ],
    steps: [
      { text: L('In Decide › Negotiations, open each record you are named in, read the computed effect of each option, choose, sign.', 'Dans Décider › Négociations, ouvrez chaque fiche où vous êtes nommé, lisez l’effet calculé de chaque option, choisissez, signez.'), go: 'task' },
    ],
    mistakes: [L('Signing without reading the effect on your own subsystem.', 'Signer sans lire l’effet sur votre propre sous-système.')],
    book: '§8.4, §4.5', videos: ['V-SCDF-19'],
  },
  'w5.budgets': {
    title: L('Close the budgets', 'Fermer les bilans'),
    why: L('The PDR baseline is the set of allocations every owner has agreed. An overrun cannot be settled by one role.',
      'La référence de la PDR est l’ensemble des allocations acceptées par chaque responsable. Un dépassement ne se règle pas par un seul rôle.'),
    produce: L('Each allocation line agreed by its owner, with the system margin stated.', 'Chaque ligne d’allocation acceptée par son responsable, avec la marge système énoncée.'),
    done: L('Every line of the allocation ledger is agreed.', 'Toutes les lignes du registre des allocations sont acceptées.'),
    consider: [
      L('Is the margin left at system level the one your policy asks for at this review?', 'La marge restante au niveau système est-elle celle que votre politique demande à cette revue ?'),
      L('Which line is agreed only because nobody looked?', 'Quelle ligne n’est acceptée que parce que personne n’a regardé ?'),
    ],
    steps: [{ text: L('In Budget › Allocation ledger, agree or dispute your line; Systems settles disputes with the roles concerned.', 'Dans Bilan › Registre des allocations, acceptez ou contestez votre ligne ; le rôle Systèmes règle les contestations avec les rôles concernés.'), go: 'task' }],
    mistakes: [L('Agreeing to a line your own estimate already exceeds.', 'Accepter une ligne que votre propre estimation dépasse déjà.')],
    book: '§8.4, §12.5', videos: ['V-SCDF-18', 'V-SCDF-02'],
  },
  'w5.pdr': {
    title: L('Run the PDR checklist and assign what fails', 'Dérouler la liste de contrôle de la PDR et attribuer ce qui échoue'),
    why: L('The gate checklist says what the review will ask for. Each failing item needs an owner before the class leaves.',
      'La liste de contrôle du jalon dit ce que la revue demandera. Chaque point en échec a besoin d’un responsable avant la fin de la séance.'),
    produce: L('The PDR checklist read by the class, each failing item with an owner and a date.', 'La liste de contrôle de la PDR lue par la classe, chaque point en échec avec un responsable et une date.'),
    done: L('No must-pass item fails, or you close the task once each failing item has an owner.', 'Aucun point obligatoire n’échoue, ou vous clôturez la tâche une fois chaque point en échec attribué.'),
    consider: [
      L('Which decision would your subteam least like to be asked about? That one goes in the slides.', 'Sur quelle décision votre sous-équipe aimerait-elle le moins être interrogée ? C’est celle-là qui va dans les diapositives.'),
      L('Is the design ready, and who says so?', 'La conception est-elle prête, et qui le dit ?'),
    ],
    steps: [
      { text: L('Open V&V › Gates › PDR and read each item.', 'Ouvrez V&V › Jalons › PDR et lisez chaque point.'), go: 'task' },
      { text: L('Record the readiness decision with what closes the open criteria.', 'Consignez la décision de maturité avec ce qui lève les critères ouverts.') },
    ],
    mistakes: [L('Reading only the count of passes.', 'Ne lire que le nombre de points réussis.')],
    book: '§16.5, §16.6, §1.4', videos: ['V-CRS-03', 'V-SCDF-23', 'V-SCDF-07'],
  },
  'w5.export': {
    title: L('Export what the PDR needs', 'Exporter ce dont la PDR a besoin'),
    why: L('The slides and the report are built from the tool’s exports, so the numbers presented are the numbers agreed.',
      'Les diapositives et le rapport se construisent à partir des exports de l’outil ; les nombres présentés sont ainsi les nombres convenus.'),
    produce: L('The PDR review data pack for the team, and your own decision log.', 'Le dossier de revue de la PDR pour l’équipe, et votre propre journal des décisions.'),
    done: L('You close the task once the pack and your log are saved where your subteam can reach them.', 'Vous clôturez la tâche une fois le dossier et votre journal enregistrés là où votre sous-équipe peut les trouver.'),
    consider: [L('Read the index of the pack: what does it list as still missing?', 'Lisez l’index du dossier : qu’indique-t-il comme encore manquant ?')],
    steps: [
      { text: L('Export › Design Reviews › PDR review data pack › ZIP.', 'Exporter › Revues de conception › Dossier de revue PDR › ZIP.') },
      { text: L('Seats › Decision log › Download PDF for your decision log.', 'Postes › Journal des décisions › Télécharger le PDF pour votre journal des décisions.') },
    ],
    mistakes: [L('Screenshots of the tool in place of exported tables.', 'Des captures d’écran de l’outil à la place des tableaux exportés.')],
    book: '§16.5', videos: ['V-SCDF-26', 'V-SCDF-15'],
  },
}

function arch(domain: string, what: Lang2, consider: Lang2[], example: Lang2, book: string, videos: string[]): TaskText {
  void domain
  return {
    title: L('Choose the architecture of your subsystem', 'Choisir l’architecture de votre sous-système'),
    why: L(`The architecture is the choice everything else in the subsystem follows from: ${what.en}. Made as a trade, it can be explained at the review.`,
      `L’architecture est le choix dont découle tout le reste du sous-système : ${what.fr}. Traité comme un compromis, il s’explique à la revue.`),
    produce: L('A decided trade between at least two architectures, with the reason the runner-up lost.', 'Un compromis décidé entre au moins deux architectures, avec la raison du rejet de la suivante.'),
    done: L('A trade owned by your role is decided, or the architecture decision is in your log.', 'Un compromis porté par votre rôle est décidé, ou la décision d’architecture figure dans votre journal.'),
    consider: [...consider, L('Which requirement decides between the candidates?', 'Quelle exigence départage les candidates ?')],
    steps: [
      { text: L('Decide › Trade studies › New trade. Name two or more architectures and the criteria that separate them.', 'Décider › Études de compromis › Nouveau compromis. Nommez deux architectures ou plus et les critères qui les séparent.'), go: 'task' },
      { text: L('Decide, and record the rationale.', 'Décidez, et consignez la justification.') },
    ],
    example,
    mistakes: [L('One architecture and a list of its good points.', 'Une seule architecture et la liste de ses qualités.'), L('Criteria with no link to a requirement.', 'Des critères sans lien avec une exigence.')],
    book, videos,
  }
}

function size(domain: string, analysis: string, what: Lang2, consider: Lang2[], book: string, videos: string[]): TaskText {
  void domain; void analysis
  return {
    title: L('Size it, then compare a second option', 'Dimensionner, puis comparer une deuxième option'),
    why: L(`The analysis checks ${what.en}. One run tells you whether a design closes; a second option tells you what the choice costs.`,
      `L’analyse vérifie ${what.fr}. Un passage dit si une conception boucle ; une deuxième option dit ce que coûte le choix.`),
    produce: L('A run on inputs your team defined, a second option with one thing changed, and the comparison of the two.', 'Un passage sur des entrées définies par votre équipe, une deuxième option où une seule chose change, et la comparaison des deux.'),
    done: L('The analysis has run on defined inputs and a second option exists.', 'L’analyse a tourné sur des entrées définies et une deuxième option existe.'),
    consider: [...consider, L('Change one thing in the second option, so the difference has one cause.', 'Ne changez qu’une chose dans la deuxième option, pour que l’écart ait une seule cause.')],
    steps: [
      { text: L('Open the analysis. Read its inputs: each shows its owner and whether it is defined.', 'Ouvrez l’analyse. Lisez ses entrées : chacune indique son responsable et si elle est définie.'), go: 'task' },
      { text: L('Define what is yours; ask the owners for the rest. Run.', 'Définissez ce qui vous revient ; demandez le reste aux responsables. Lancez.') },
      { text: L('"Compare a second option": name it, change one value, run again, read the two side by side.', '« Comparer une deuxième option » : nommez-la, changez une valeur, relancez, lisez les deux côte à côte.') },
      { text: L('"Use in a trade" carries the comparison into a trade, where you decide.', '« Utiliser dans un compromis » reporte la comparaison dans un compromis, où vous décidez.') },
    ],
    mistakes: [L('Running on values nobody chose.', 'Lancer sur des valeurs que personne n’a choisies.'), L('Changing several things at once between two options.', 'Changer plusieurs choses à la fois entre deux options.')],
    book, videos,
  }
}

// ─── screens ─────────────────────────────────────────────────────────────────

export interface ScreenText { what: Lang2; enter: Lang2; from: Lang2; book: string }

/** Help for each activity tab (and the wizard steps): what it is for, what to enter, where the numbers come from. */
export const SCREEN_TEXT: Record<string, ScreenText> = {
  blocks: {
    what: L('The product tree at the level you are in: mission, segments, systems, subsystems, units.', 'L’arborescence produit au niveau où vous êtes : mission, segments, systèmes, sous-systèmes, unités.'),
    enter: L('Name, description, and for hardware the mass and average power. Double-click a block in the diagram to go one level down.', 'Nom, description, et pour le matériel la masse et la puissance moyenne. Double-cliquez sur un bloc du schéma pour descendre d’un niveau.'),
    from: L('Mass and power come from your own estimate or from a catalogue item chosen under Equipment.', 'La masse et la puissance viennent de votre estimation ou d’un article du catalogue choisi dans Équipements.'),
    book: '§8.1, §8.2',
  },
  requirements: {
    what: L('Needs and requirements by level, with the parent of each and how it will be verified.', 'Besoins et exigences par niveau, avec le parent de chacun et son mode de vérification.'),
    enter: L('One "shall" sentence, a threshold with its unit, a verification method (analysis, test, inspection, review).', 'Une phrase avec « doit », un seuil avec son unité, une méthode de vérification (analyse, essai, inspection, revue).'),
    from: L('Thresholds come from a need’s measure or from the parent requirement, split between the children.', 'Les seuils viennent de la mesure d’un besoin ou de l’exigence parente, répartie entre les enfants.'),
    book: '§5.2, §5.3, §5.5',
  },
  trace: {
    what: L('The mission need on one page (problem, stakeholders, objectives, mission definition) and the tree that links needs to requirements.', 'Le besoin de mission sur une page (problème, parties prenantes, objectifs, définition de mission) et l’arbre qui relie besoins et exigences.'),
    enter: L('The mission definition: class, design life, mass limit, payload performance. Each is confirmed by its owner before analyses use it.', 'La définition de mission : classe, durée de vie, limite de masse, performances de la charge utile. Chacune est confirmée par son responsable avant d’être utilisée par les analyses.'),
    from: L('From the needs your class wrote and the trades it decided.', 'Des besoins rédigés par votre classe et des compromis qu’elle a décidés.'),
    book: '§4.3, §5.4',
  },
  modes: {
    what: L('The operating modes, the power each unit draws in each mode, the energy per orbit and the data chain.', 'Les modes de fonctionnement, la puissance de chaque unité dans chaque mode, l’énergie par orbite et la chaîne de données.'),
    enter: L('Modes with entry and exit conditions; per unit, on or off and the power in each mode; the share of the orbit of each mode.', 'Les modes avec leurs conditions d’entrée et de sortie ; par unité, allumée ou éteinte et la puissance dans chaque mode ; la part d’orbite de chaque mode.'),
    from: L('Powers from each subteam’s estimate or datasheet; shares of the orbit from the concept of operations.', 'Les puissances viennent de l’estimation ou de la fiche technique de chaque sous-équipe ; les parts d’orbite, du concept d’opérations.'),
    book: '§18.2, §8.4',
  },
  budget: {
    what: L('Mass, power, data and cost added up over the tree, with margins and the allocation each owner has agreed.', 'Masse, puissance, données et coût cumulés sur l’arborescence, avec les marges et l’allocation acceptée par chaque responsable.'),
    enter: L('Your subsystem’s estimate; the allocation Systems proposes; your agreement or dispute.', 'L’estimation de votre sous-système ; l’allocation proposée par le rôle Systèmes ; votre accord ou votre contestation.'),
    from: L('The margin by maturity follows the policy shown above the table; the system margin depends on the review.', 'La marge par maturité suit la politique affichée au-dessus du tableau ; la marge système dépend de la revue.'),
    book: '§8.4, §12.5',
  },
  decide: {
    what: L('Trade studies and the registers around decisions: open items, change proposals, negotiations.', 'Les études de compromis et les registres autour des décisions : points ouverts, propositions de modification, négociations.'),
    enter: L('Options you name, criteria tied to a need or requirement, weights set before scoring, scores, then the decision and its rationale.', 'Des options que vous nommez, des critères reliés à un besoin ou à une exigence, des poids fixés avant de noter, des notes, puis la décision et sa justification.'),
    from: L('Scores from analysis results, datasheets or stated judgement; say which in the evidence line.', 'Les notes viennent de résultats d’analyse, de fiches techniques ou d’un jugement énoncé ; dites lequel dans la ligne des preuves.'),
    book: '§4.5, §4.7',
  },
  analyses: {
    what: L('Each analysis states its purpose, the inputs it reads with their owners, what it produces and which decision it informs.', 'Chaque analyse énonce son but, les entrées qu’elle lit avec leurs responsables, ce qu’elle produit et la décision qu’elle éclaire.'),
    enter: L('Confirm each input you own ("ours"), or accept the offered default; that is logged with your name. Run when the required inputs are defined.', 'Confirmez chaque entrée dont vous êtes responsable (« la nôtre »), ou acceptez la valeur par défaut proposée ; c’est consigné à votre nom. Lancez quand les entrées requises sont définies.'),
    from: L('Inputs are edited where each input line says; the analysis reads them from the model.', 'Les entrées se modifient à l’endroit indiqué sur chaque ligne ; l’analyse les lit dans le modèle.'),
    book: '§8.4',
  },
  interfaces: {
    what: L('The links between blocks at this level: power, data, mechanical, thermal, radio.', 'Les liaisons entre blocs à ce niveau : énergie, données, mécanique, thermique, radio.'),
    enter: L('For each suggested link: accept, edit or reject, with the role at the other end.', 'Pour chaque liaison suggérée : accepter, modifier ou rejeter, avec le rôle situé à l’autre bout.'),
    from: L('Voltages, buses and rates from the equipment chosen on both sides.', 'Les tensions, bus et débits viennent des équipements choisis des deux côtés.'),
    book: '§8.3, §15.3',
  },
  spacecraft: {
    what: L('The spacecraft as a stack of units in its envelope, with mass properties.', 'Le satellite vu comme un empilement d’unités dans son enveloppe, avec ses propriétés de masse.'),
    enter: L('The position of each unit in the stack.', 'La position de chaque unité dans l’empilement.'),
    from: L('Unit sizes from the catalogue; the envelope from the deployer standard.', 'Les dimensions des unités viennent du catalogue ; l’enveloppe, de la norme du déployeur.'),
    book: '§12.1',
  },
  functions: {
    what: L('What the mission must do, decomposed and allocated to blocks.', 'Ce que la mission doit faire, décomposé et alloué aux blocs.'),
    enter: L('Functions as verb and object; the block that performs each.', 'Les fonctions sous la forme verbe et objet ; le bloc qui réalise chacune.'),
    from: L('From the objectives and the concept of operations.', 'Des objectifs et du concept d’opérations.'),
    book: '§6.1, §6.3',
  },
  electrical: {
    what: L('Power rails and lines: which unit is fed from which rail, with protection.', 'Rails et lignes d’alimentation : quelle unité est alimentée par quel rail, avec sa protection.'),
    enter: L('Rail voltages, the line of each unit and its current limit.', 'Les tensions des rails, la ligne de chaque unité et sa limite de courant.'),
    from: L('From unit datasheets and the power by mode.', 'Des fiches techniques des unités et de la puissance par mode.'),
    book: '§9.1',
  },
  data: {
    what: L('Data buses and the units on each.', 'Les bus de données et les unités raccordées à chacun.'),
    enter: L('Bus type and rate; which unit talks on which bus.', 'Le type et le débit de chaque bus ; quelle unité communique sur quel bus.'),
    from: L('From the interfaces of the chosen equipment.', 'Des interfaces des équipements choisis.'),
    book: '§12.3',
  },
  icd: {
    what: L('The interface control table: what each interface carries, issue by issue.', 'Le tableau de contrôle des interfaces : ce que porte chaque interface, version par version.'),
    enter: L('The items exchanged on each interface.', 'Les éléments échangés sur chaque interface.'),
    from: L('From the accepted interfaces.', 'Des interfaces acceptées.'),
    book: '§15.3',
  },
  tmtc: {
    what: L('Telemetry and telecommand: housekeeping packets and their rates.', 'Télémesure et télécommande : paquets de servitude et leurs cadences.'),
    enter: L('Which parameters go in which packet, and how often.', 'Quels paramètres vont dans quel paquet, et à quelle cadence.'),
    from: L('From what operators must see to judge the health of each unit.', 'De ce que les opérateurs doivent voir pour juger de l’état de chaque unité.'),
    book: '§12.3, §17.3',
  },
  fdir: {
    what: L('Faults, how each is detected, and what the spacecraft or the ground does about it.', 'Les pannes, la détection de chacune, et ce que fait le satellite ou le sol en réponse.'),
    enter: L('Per fault: the symptom, the level that handles it, the action.', 'Par panne : le symptôme, le niveau qui la traite, l’action.'),
    from: L('From the failure modes of your units.', 'Des modes de défaillance de vos unités.'),
    book: '§18.3',
  },
  aocs: {
    what: L('Attitude control modes and the transitions between them.', 'Les modes de contrôle d’attitude et les transitions entre eux.'),
    enter: L('Per mode: sensors and actuators in use, entry and exit conditions.', 'Par mode : capteurs et actionneurs utilisés, conditions d’entrée et de sortie.'),
    from: L('From the pointing need of each mission mode.', 'Du besoin de pointage de chaque mode de mission.'),
    book: '§10.1',
  },
  ops: {
    what: L('The operations concept: phases, passes and who does what on the ground.', 'Le concept d’opérations : phases, passages et qui fait quoi au sol.'),
    enter: L('The activities of each phase and the passes they need.', 'Les activités de chaque phase et les passages qu’elles demandent.'),
    from: L('From the modes and the contact times of the ground analysis.', 'Des modes et des temps de contact de l’analyse du segment sol.'),
    book: '§18.1, §17.4',
  },
  licensing: {
    what: L('What the design implies for spectrum, remote-sensing and debris licences.', 'Ce que la conception implique pour les licences de fréquences, de télédétection et de débris.'),
    enter: L('The band and the disposal approach; the rest is read from the design.', 'La bande et l’approche de fin de vie ; le reste est lu dans la conception.'),
    from: L('From the link and orbit decisions.', 'Des décisions sur la liaison et sur l’orbite.'),
    book: '§2.6, §2.7, §3.6',
  },
  diagrams: {
    what: L('Diagrams drawn from the model, to read and download.', 'Des schémas tirés du modèle, à lire et à télécharger.'),
    enter: L('This view is read-only.', 'Cette vue est en lecture seule.'),
    from: L('From the blocks, functions and interfaces.', 'Des blocs, des fonctions et des interfaces.'),
    book: '§8.2',
  },
  'wizard:problem': {
    what: L('The problem the mission solves, before any solution.', 'Le problème que résout la mission, avant toute solution.'),
    enter: L('What gap exists, who is affected, what happens if nothing is done.', 'Quel manque existe, qui est concerné, ce qui se passe si rien n’est fait.'),
    from: L('From the mission idea your team was given or chose.', 'De l’idée de mission donnée à votre équipe ou choisie par elle.'),
    book: '§4.1',
  },
  'wizard:stakeholders': {
    what: L('Who cares about the mission and what each needs; the objectives with their measures.', 'Qui est concerné par la mission et ce dont chacun a besoin ; les objectifs avec leurs mesures.'),
    enter: L('A row per stakeholder with its key need; at least two objectives, each with how it is measured.', 'Une ligne par partie prenante avec son besoin principal ; au moins deux objectifs, chacun avec sa mesure.'),
    from: L('Ask who pays, who uses, who operates, who regulates.', 'Demandez-vous qui finance, qui utilise, qui exploite, qui réglemente.'),
    book: '§4.2, §4.3',
  },
  'wizard:alternatives': {
    what: L('Ways of meeting the need, in space and on the ground.', 'Les façons de répondre au besoin, dans l’espace et au sol.'),
    enter: L('The alternative chosen and why the others do not meet the objectives.', 'L’option retenue et pourquoi les autres ne tiennent pas les objectifs.'),
    from: L('The figures on the cards are generic. Check them against your objectives.', 'Les chiffres des cartes sont génériques. Confrontez-les à vos objectifs.'),
    book: '§4.6',
  },
  'wizard:architecture': {
    what: L('The starting segments of the mission and the first choices that can be made now.', 'Les segments de départ de la mission et les premiers choix possibles dès maintenant.'),
    enter: L('The architecture; spacecraft class, orbit type and launch approach. The rest is decided in later tasks.', 'L’architecture ; la classe du satellite, le type d’orbite et l’approche de lancement. Le reste se décide dans des tâches ultérieures.'),
    from: L('From the objectives. Values offered on the page are starting points and are not treated as defined.', 'Des objectifs. Les valeurs proposées sur la page sont des points de départ et ne sont pas tenues pour définies.'),
    book: '§7.3, §8.1, §12.1',
  },
}

/** Content key → text for a role's task ({{sub}} replaced by the role's subsystem). */
export function taskText(contentKey: string, role: string | undefined, lang: string | undefined): {
  title: string; why: string; produce: string; done: string; consider: string[]; steps: Array<{ text: string; go?: StepText['go'] }>
  example: string; mistakes: string[]; book: string; videos: string[]; more?: string
} | null {
  const t = TASK_TEXT[contentKey]
  if (!t) return null
  const fr = (lang || 'en').startsWith('fr')
  const subName = role && ROLE_SUBSYSTEM[role] ? (fr ? ROLE_SUBSYSTEM[role].fr : ROLE_SUBSYSTEM[role].en) : (fr ? 'votre sous-système' : 'your subsystem')
  const withSub = (s: string) => {
    if (fr) return s.replace(/\{\{sub\}\}/g, articleFr(subName)).replace(/\bde le /g, 'du ').replace(/\bde les /g, 'des ')
    const own = subName.startsWith('your ')
    return s.replace(/The \{\{sub\}\}/g, own ? `Y${subName.slice(1)}` : `The ${subName}`)
      .replace(/the \{\{sub\}\}/g, own ? subName : `the ${subName}`).replace(/\{\{sub\}\}/g, subName)
  }
  const p = (x: Lang2 | undefined) => withSub(pickText(x, lang))
  return {
    title: p(t.title), why: p(t.why), produce: p(t.produce), done: p(t.done), consider: t.consider.map(p),
    steps: t.steps.map(s => ({ text: p(s.text), go: s.go })), example: p(t.example), mistakes: t.mistakes.map(p), book: t.book, videos: t.videos, more: t.more,
  }
}

/** "la charge utile", "le sous-système de puissance", "les sous-systèmes …", "votre sous-système". */
function articleFr(name: string): string {
  if (name.startsWith('votre ')) return name
  if (name.startsWith('sous-systèmes')) return `les ${name}`
  if (name.startsWith('sous-système')) return `le ${name}`
  return `la ${name}`
}

// ─── verification planning and regulation (winter 2027, SPACECDF_VERIFICATION.md) ───────────────
const VV_TASK_TEXT: Record<string, TaskText> = {
  'w2.verify': {
    title: L('Say how each need will be checked', 'Dire comment chaque besoin sera vérifié'),
    why: L('A need nobody can check is a wish. Saying now how it will be checked shows whether its measure can be observed, and by whom, before the design depends on it.',
      'Un besoin que personne ne peut vérifier reste un souhait. Dire maintenant comment il sera vérifié montre si sa mesure peut être observée, et par qui, avant que la conception en dépende.'),
    produce: L('For every need and every mission requirement, at least one verification entry (method, level, stage, what will be done, the success criterion, the responsible role), or a recorded reason why it cannot be checked as written.',
      'Pour chaque besoin et chaque exigence de mission, au moins une entrée de vérification (méthode, niveau, étape, ce qui sera fait, critère de réussite, rôle responsable), ou une raison consignée qui dit pourquoi elle ne peut pas être vérifiée telle qu’écrite.'),
    done: L('Every need and mission requirement shows its checks on its row, and each must-have need or mission requirement has a check that reaches acceptance or in-orbit commissioning, on itself or through the requirements under it.',
      'Chaque besoin et chaque exigence de mission montre ses vérifications sur sa ligne, et chaque besoin ou exigence de mission essentiels a une vérification qui atteint la recette ou la recette en orbite, sur lui-même ou par les exigences qui en découlent.'),
    consider: [
      L('Can the measure be observed at all? If you cannot say what result would fail, the need has no measure yet.', 'La mesure peut-elle seulement être observée ? Si vous ne pouvez pas dire quel résultat échouerait, le besoin n’a pas encore de mesure.'),
      L('Which needs can only be shown in orbit, and which can be shown earlier by analysis of the design?', 'Quels besoins ne se montrent qu’en orbite, et lesquels se montrent plus tôt par analyse de la conception ?'),
      L('Who will produce the evidence: a stakeholder, the operations team, a subsystem role?', 'Qui produira la preuve : une partie prenante, l’équipe des opérations, un rôle de sous-système ?'),
    ],
    steps: [
      { text: L('Open each need and press its verification chip. The tool may offer a starting suggestion from the type and level: accept it, change it or discard it. Your choice is logged.', 'Ouvrez chaque besoin et touchez sa pastille de vérification. L’outil peut proposer une suggestion de départ tirée du type et du niveau : acceptez-la, modifiez-la ou écartez-la. Votre choix est consigné.'), go: 'task' },
      { text: L('Write what will be done in one sentence and the success criterion from the need’s measure.', 'Écrivez ce qui sera fait en une phrase et le critère de réussite à partir de la mesure du besoin.') },
      { text: L('Do the same for the mission requirements, then run the SMART check: its “verifiable: how?” line lists what is left.', 'Faites de même pour les exigences de mission, puis lancez la vérification SMART : sa ligne « vérifiable : comment ? » liste ce qui reste.') },
      { text: L('Open the verification matrix to see the gaps of the whole set.', 'Ouvrez la matrice de vérification pour voir les lacunes de l’ensemble.'), go: { level: 4, panel: 'blocks', section: 'matrix' } },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: the geolocation requirement (Level-2 products within 120 m after registration) is shown first by analysis of the pointing and timing budgets at PDR, then by a check in commissioning that registers real scenes to Landsat. The need it serves, community ice maps, closes only in orbit.',
      'Un raisonnement de l’équipe Northern Fire and Ice : l’exigence de géolocalisation (produits de niveau 2 à 120 m près après recalage) se montre d’abord par analyse des bilans de pointage et de datation à la PDR, puis par une vérification en recette en orbite qui recale de vraies scènes sur Landsat. Le besoin qu’elle sert, des cartes de glace pour les communautés, ne se clôt qu’en orbite.'),
    mistakes: [
      L('“Tested by analysis”: a test and an analysis are two methods with two kinds of evidence. Choose one per entry, and add a second entry if both are needed.', '« Essayé par analyse » : un essai et une analyse sont deux méthodes avec deux sortes de preuve. Choisissez-en une par entrée, et ajoutez une seconde entrée s’il faut les deux.'),
      L('A success criterion written after the result is known. Write it now, from the measure.', 'Un critère de réussite écrit après coup. Écrivez-le maintenant, à partir de la mesure.'),
      L('Accepting every suggestion without reading it. The suggestion knows the type and level of the requirement, nothing about your mission.', 'Accepter toutes les suggestions sans les lire. La suggestion connaît le type et le niveau de l’exigence, rien de votre mission.'),
    ],
    book: '§14.2, §14.4, §5.5', more: 'D2 §13.1, §13.2; V1 §2.1, §2.2', videos: ['V-SCDF-27', 'V-DES-12'],
  },
  'w3.verify': {
    title: L('Define verification for your requirements', 'Définir la vérification de vos exigences'),
    why: L('Each requirement of {{sub}} will be closed by evidence your role produces. Planning it now shows which models, facilities and tests the design needs, and which requirements cannot be checked as written.',
      'Chaque exigence de {{sub}} sera close par une preuve que votre rôle produit. La planifier maintenant montre quels modèles, installations et essais la conception exige, et quelles exigences ne peuvent pas être vérifiées telles qu’écrites.'),
    produce: L('For each requirement of {{sub}}, one or more verification entries: where it is checked (unit, subsystem, spacecraft, in orbit), at which stage, on which model, with which facility, and what passes.',
      'Pour chaque exigence de {{sub}}, une ou plusieurs entrées de vérification : où elle est vérifiée (équipement, sous-système, véhicule, en orbite), à quelle étape, sur quel modèle, avec quelle installation, et ce qui passe.'),
    done: L('Every requirement of {{sub}} has an entry or a recorded reason, and no test is left without a success criterion.',
      'Chaque exigence de {{sub}} a une entrée ou une raison consignée, et aucun essai ne reste sans critère de réussite.'),
    consider: [
      L('At which level is the evidence conclusive, and at which level are the interfaces it depends on present?', 'À quel niveau la preuve est-elle concluante, et à quel niveau les interfaces dont elle dépend sont-elles présentes ?'),
      L('Does an analysis need a test to validate its model (thermal balance, modal survey, array illumination)?', 'Une analyse a-t-elle besoin d’un essai pour valider son modèle (équilibre thermique, analyse modale, éclairement des panneaux) ?'),
      L('For software: what is shown by unit tests, what by integration on the flat-sat, what only by a system test?', 'Pour le logiciel : qu’est-ce qui se montre par des essais unitaires, par l’intégration sur le banc à plat, et seulement par un essai système ?'),
      L('How do the checks of your requirements roll up to the system requirement above them?', 'Comment les vérifications de vos exigences remontent-elles vers l’exigence système au-dessus ?'),
    ],
    steps: [
      { text: L('Open your requirements and, row by row, add the verification entries.', 'Ouvrez vos exigences et, ligne par ligne, ajoutez les entrées de vérification.'), go: 'task' },
      { text: L('Name the model or item (design files, EM, flat-sat, PFM) and the facility or tool for each entry.', 'Nommez le modèle ou l’article (dossiers de conception, EM, banc à plat, PFM) et l’installation ou l’outil de chaque entrée.') },
      { text: L('Look at the parent requirement’s roll-up: does your part reach its level?', 'Regardez la remontée de l’exigence parente : votre partie atteint-elle son niveau ?') },
      { text: L('Filter the matrix by your role to see your gaps.', 'Filtrez la matrice par votre rôle pour voir vos lacunes.'), go: { level: 4, panel: 'blocks', section: 'matrix' } },
    ],
    example: L('One way the Northern Fire and Ice team reasoned about its pointing requirement (boresight within 1.0 deg, 3 sigma): an analysis at subsystem level at PDR, a closed-loop test on the flat-sat engineering model at qualification, and a check against stars in commissioning. Three entries on one requirement, at three levels.',
      'Un raisonnement de l’équipe Northern Fire and Ice sur son exigence de pointage (axe de visée à 1,0° près, 3 sigma) : une analyse au niveau sous-système à la PDR, un essai en boucle fermée sur le modèle d’ingénierie du banc à plat en qualification, et une vérification sur les étoiles en recette en orbite. Trois entrées sur une exigence, à trois niveaux.'),
    mistakes: [
      L('Verifying a spacecraft requirement only at unit level: the interfaces that matter are not there yet.', 'Vérifier une exigence du véhicule seulement au niveau équipement : les interfaces qui comptent n’y sont pas encore.'),
      L('Closing by analysis with a model nobody plans to validate.', 'Clore par une analyse dont personne ne prévoit de valider le modèle.'),
      L('Leaving the responsible role empty: a line closed by nobody stays open.', 'Laisser le rôle responsable vide : une ligne close par personne reste ouverte.'),
    ],
    book: '§14.2, §14.3, §14.4', more: 'D2 §13.2, §13.3; V1 §2.1, §2.2, §3.1', videos: ['V-SCDF-27', 'V-DES-12'],
  },
  'w3.lic.spectrum': {
    title: L('Spectrum licence and ISED', 'Licence de spectre et ISDE'),
    why: L('No radio may transmit without an assignment. The frequencies, powers and stations the design chooses are what ISED licenses and the ITU records, and the filing takes longer than the design.',
      'Aucune radio ne peut émettre sans assignation. Les fréquences, puissances et stations choisies par la conception sont ce que l’ISDE autorise et ce que l’UIT inscrit, et le dépôt prend plus de temps que la conception.'),
    produce: L('The licensing path and filing dates for each link, entered in the Licensing tab, and the requirements these obligations give, each with its verification.',
      'La voie de licence et les dates de dépôt de chaque liaison, saisies dans l’onglet Licences, et les exigences que ces obligations donnent, chacune avec sa vérification.'),
    done: L('The frequency assignments come from the design, the filings have dates, and each spectrum requirement has a verification entry.',
      'Les assignations de fréquences viennent de la conception, les dépôts ont des dates, et chaque exigence de spectre a une entrée de vérification.'),
    consider: [
      L('Amateur, experimental or commercial: which route fits the mission’s purpose and data?', 'Amateur, expérimentale ou commerciale : quelle voie convient au but de la mission et à ses données ?'),
      L('Which earth stations need their own licence, and which are partners’ stations?', 'Quelles stations terriennes ont besoin de leur propre licence, et lesquelles sont des stations de partenaires ?'),
      L('How will you show the transmitter stays inside its licence: review of the design, a test of the emitted power and bandwidth, inspection of the licence?', 'Comment montrerez-vous que l’émetteur reste dans sa licence : revue de conception, essai de puissance et de largeur de bande émises, inspection de la licence ?'),
    ],
    steps: [
      { text: L('With the Team leader, fill the Licensing tab: frequencies, stations, filings (the Team leader and Comms seats edit it).', 'Avec le chef d’équipe, remplissez l’onglet Licences : fréquences, stations, dépôts (les postes Chef d’équipe et Communications le modifient).'), go: 'task' },
      { text: L('Write each obligation as a requirement of type regulatory, then give it a verification entry.', 'Écrivez chaque obligation comme une exigence de type réglementaire, puis donnez-lui une entrée de vérification.'), go: { level: 0, panel: 'requirements', section: 'mission' } },
      { text: L('Record the licensing path decision.', 'Consignez la décision sur la voie de licence.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: “An ISED earth station licence for each of the 4 ground stations shall be granted at least 12 months before launch” is checked by review of the filing plan at PDR, then by inspection of the licences before shipment.',
      'Un raisonnement de l’équipe Northern Fire and Ice : « Une licence de station terrienne de l’ISDE pour chacune des 4 stations sol doit être accordée au moins 12 mois avant le lancement » se vérifie par revue du plan de dépôt à la PDR, puis par inspection des licences avant l’expédition.'),
    mistakes: [
      L('Treating the licence as paperwork for later: the filing dates sit on the critical path.', 'Traiter la licence comme de la paperasse pour plus tard : les dates de dépôt sont sur le chemin critique.'),
      L('Writing the obligation without a verification: a licence condition is a requirement like any other.', 'Écrire l’obligation sans vérification : une condition de licence est une exigence comme une autre.'),
    ],
    book: '§2.7', more: 'L1 §5.3, §5.4; L1 §1.4', videos: ['V-SCDF-21'],
  },
  'w3.lic.remote': {
    title: L('Remote sensing licence (RSSSA)', 'Licence de télédétection (LSTS)'),
    why: L('A Canadian operator of an imaging satellite needs an operating licence under the Remote Sensing Space Systems Act. Its conditions on commanding and on data shape the payload, the link and the ground segment.',
      'Un exploitant canadien de satellite d’imagerie a besoin d’une licence d’exploitation en vertu de la Loi sur les systèmes de télédétection spatiale. Ses conditions sur la commande et les données façonnent la charge utile, la liaison et le segment sol.'),
    produce: L('The decision on whether the Act applies, the licence conditions you plan for, and the requirements they give, each with its verification.',
      'La décision sur l’application de la Loi, les conditions de licence que vous prévoyez, et les exigences qu’elles donnent, chacune avec sa vérification.'),
    done: L('The RSSSA part of the Licensing tab is filled from the design, and each requirement it gives (command protection, data protection, disposal) has a verification entry.',
      'La partie LSTS de l’onglet Licences est remplie à partir de la conception, et chaque exigence qu’elle donne (protection de la commande, protection des données, élimination) a une entrée de vérification.'),
    consider: [
      L('Does the sensor and its resolution put the mission under the Act? Who is the operator?', 'Le capteur et sa résolution placent-ils la mission sous la Loi ? Qui est l’exploitant ?'),
      L('Which conditions become design requirements: encrypted commanding, protected data, a disposal plan?', 'Quelles conditions deviennent des exigences de conception : commande chiffrée, données protégées, plan d’élimination ?'),
    ],
    steps: [
      { text: L('Read the RSSSA section of the Licensing tab with the Team leader, who enters it.', 'Lisez la section LSTS de l’onglet Licences avec le chef d’équipe, qui la saisit.'), go: 'task' },
      { text: L('Write the requirements the conditions give and their verification: a test for encrypted commanding, a review for the data protection plan.', 'Écrivez les exigences que donnent les conditions et leur vérification : un essai pour la commande chiffrée, une revue pour le plan de protection des données.'), go: { level: 0, panel: 'requirements', section: 'mission' } },
      { text: L('Record the RSSSA decision.', 'Consignez la décision LSTS.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: “Every telecommand accepted by the spacecraft shall be authenticated and encrypted” is checked by a test at qualification on the flat-sat, with a rejected unauthenticated command as the success criterion.',
      'Un raisonnement de l’équipe Northern Fire and Ice : « Chaque télécommande acceptée par le véhicule doit être authentifiée et chiffrée » se vérifie par un essai en qualification sur le banc à plat, avec le rejet d’une commande non authentifiée comme critère de réussite.'),
    mistakes: [
      L('Assuming a university mission is exempt without checking the Act’s criteria.', 'Supposer qu’une mission universitaire est exemptée sans vérifier les critères de la Loi.'),
      L('Leaving the command protection plan to the ground segment alone: the spacecraft must reject what is not authenticated.', 'Laisser le plan de protection de la commande au seul segment sol : le véhicule doit rejeter ce qui n’est pas authentifié.'),
    ],
    book: '§2.6', more: 'L1 §7.2, §7.3, §7.4', videos: ['V-SCDF-21'],
  },
  'w4.lic.debris': {
    title: L('Debris mitigation and the 5-year rule', 'Réduction des débris et règle des 5 ans'),
    why: L('The licence asks that the spacecraft leave orbit within 5 years of the end of the mission, with a stated probability, and that it be passivated. Orbit, mass, area and the disposal device decide whether it can.',
      'La licence demande que le véhicule quitte l’orbite dans les 5 ans suivant la fin de la mission, avec une probabilité indiquée, et qu’il soit passivé. L’orbite, la masse, la surface et le dispositif d’élimination décident s’il le peut.'),
    produce: L('The disposal approach in the Licensing tab (the Propulsion seat edits that part), its analysis, and the debris requirements with their verification.',
      'L’approche d’élimination dans l’onglet Licences (le poste Propulsion modifie cette partie), son analyse, et les exigences sur les débris avec leur vérification.'),
    done: L('The disposal analysis is run on the current design, and each debris requirement (lifetime, probability, casualty risk, passivation) has a verification entry.',
      'L’analyse d’élimination tourne sur la conception actuelle, et chaque exigence sur les débris (durée de vie, probabilité, risque de victimes, passivation) a une entrée de vérification.'),
    consider: [
      L('Natural decay or a device: does the orbit decay in time at solar minimum?', 'Décroissance naturelle ou dispositif : l’orbite décroît-elle à temps au minimum solaire ?'),
      L('Which parts are verified by analysis (lifetime, casualty risk) and which by test (deployment of the sail, passivation command)?', 'Quelles parties se vérifient par analyse (durée de vie, risque de victimes) et lesquelles par essai (déploiement de la voile, commande de passivation) ?'),
    ],
    steps: [
      { text: L('Open the disposal part of the Licensing tab and run the analysis on the design as it stands.', 'Ouvrez la partie élimination de l’onglet Licences et lancez l’analyse sur la conception actuelle.'), go: 'task' },
      { text: L('Give each debris requirement its verification: analysis for the lifetime, test for the deployment, inspection for released objects.', 'Donnez à chaque exigence sur les débris sa vérification : analyse pour la durée de vie, essai pour le déploiement, inspection pour les objets libérés.'), go: { level: 0, panel: 'requirements', section: 'mission' } },
      { text: L('Record the debris decision.', 'Consignez la décision sur les débris.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: re-entry within 5 years with at least 0.90 probability is shown by analysis at PDR (lifetime at solar minimum with the drag sail), and the sail deployment by a test on the flight model with its independent timer.',
      'Un raisonnement de l’équipe Northern Fire and Ice : la rentrée dans les 5 ans avec une probabilité d’au moins 0,90 se montre par analyse à la PDR (durée de vie au minimum solaire avec la voile de traînée), et le déploiement de la voile par un essai sur le modèle de vol avec sa minuterie indépendante.'),
    mistakes: [
      L('Computing the lifetime at a single solar activity level.', 'Calculer la durée de vie à un seul niveau d’activité solaire.'),
      L('Planning the disposal device without a test of its deployment.', 'Prévoir le dispositif d’élimination sans essai de son déploiement.'),
    ],
    book: '§7.5', more: 'L1 §12; L1 §1.4', videos: ['V-SCDF-21'],
  },
  'w4.lic.launch': {
    title: L('Launch and registration', 'Lancement et immatriculation'),
    why: L('The launch provider’s interface document and the registration of the spacecraft as a space object are obligations with dates. Both depend on design data: mass, envelope, inhibits, orbit.',
      'Le document d’interface du lanceur et l’immatriculation du véhicule comme objet spatial sont des obligations datées. Les deux dépendent de données de conception : masse, enveloppe, inhibitions, orbite.'),
    produce: L('The launch and registration items of the Licensing tab, and the requirements they give (deployer compatibility, inhibits, registration within its deadline), each with its verification.',
      'Les éléments lancement et immatriculation de l’onglet Licences, et les exigences qu’ils donnent (compatibilité avec le déployeur, inhibitions, immatriculation dans son délai), chacune avec sa vérification.'),
    done: L('Each launch and registration requirement has a verification entry that names its stage: a fit check and inspection before shipment, a registration record after launch.',
      'Chaque exigence de lancement et d’immatriculation a une entrée de vérification qui nomme son étape : un contrôle d’ajustement et une inspection avant l’expédition, un enregistrement d’immatriculation après le lancement.'),
    consider: [
      L('Which requirements close before shipment (pre-launch) and which only after launch?', 'Quelles exigences se closent avant l’expédition (avant lancement) et lesquelles seulement après le lancement ?'),
      L('Who holds the registration duty: the operator, the university, the State?', 'Qui porte l’obligation d’immatriculation : l’exploitant, l’université, l’État ?'),
    ],
    steps: [
      { text: L('Read the launch and registration items of the Licensing tab with the Team leader.', 'Lisez les éléments lancement et immatriculation de l’onglet Licences avec le chef d’équipe.'), go: 'task' },
      { text: L('Write the requirements and their verification at the stage where each closes.', 'Écrivez les exigences et leur vérification à l’étape où chacune se clôt.'), go: { level: 0, panel: 'requirements', section: 'mission' } },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: “The orbital data needed for UN registration shall be sent to the national registry within 60 days of launch” is verified by inspection of the record sent, at the in-orbit stage.',
      'Un raisonnement de l’équipe Northern Fire and Ice : « Les données orbitales nécessaires à l’immatriculation auprès de l’ONU doivent être envoyées au registre national dans les 60 jours suivant le lancement » se vérifie par inspection de l’enregistrement envoyé, à l’étape en orbite.'),
    mistakes: [
      L('Leaving the launch interface to the provider: the inhibits and the envelope are your design.', 'Laisser l’interface lanceur au fournisseur : les inhibitions et l’enveloppe relèvent de votre conception.'),
    ],
    book: '§2.5', more: 'L1 §3.3, §9; V1 §15.1', videos: ['V-SCDF-21'],
  },
  'w4.lic.export': {
    title: L('Controlled goods and export screening', 'Marchandises contrôlées et contrôle des exportations'),
    why: L('Some parts (sensors, encryption, propulsion) may be controlled goods or need an export permit. The screening decides suppliers, who may handle the hardware, and dates.',
      'Certaines pièces (capteurs, chiffrement, propulsion) peuvent être des marchandises contrôlées ou exiger une licence d’exportation. Le contrôle décide des fournisseurs, de qui peut manipuler le matériel, et des dates.'),
    produce: L('The screening of the selected equipment, the decision on what needs a licence or registration, and the requirements it gives, each with its verification.',
      'Le contrôle des équipements retenus, la décision sur ce qui exige une licence ou un enregistrement, et les exigences qui en découlent, chacune avec sa vérification.'),
    done: L('Every part flagged by the screening has an owner and an action, and each export requirement is verified (inspection of the classification or permit at the stage it is needed).',
      'Chaque pièce signalée par le contrôle a un responsable et une action, et chaque exigence d’exportation est vérifiée (inspection de la classification ou de la licence à l’étape où elle est nécessaire).'),
    consider: [
      L('Which selected parts are US-origin or carry encryption, and what does the screening say about each?', 'Quelles pièces retenues sont d’origine américaine ou contiennent du chiffrement, et que dit le contrôle de chacune ?'),
      L('Before which order or which shipment must the classification be in hand?', 'Avant quelle commande ou quelle expédition la classification doit-elle être obtenue ?'),
    ],
    steps: [
      { text: L('Open the export-control part of the Licensing tab and read the screening of your equipment.', 'Ouvrez la partie contrôle des exportations de l’onglet Licences et lisez le contrôle de vos équipements.'), go: 'task' },
      { text: L('Write the requirement for each action (a classification, a permit) and its verification by inspection of the document.', 'Écrivez l’exigence de chaque action (une classification, une licence) et sa vérification par inspection du document.'), go: { level: 0, panel: 'requirements', section: 'mission' } },
      { text: L('Record the export decision.', 'Consignez la décision sur les exportations.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: “A written export classification of the SWIR camera from the supplier shall be obtained before the breadboard order” is verified by inspection of that letter, at development stage.',
      'Un raisonnement de l’équipe Northern Fire and Ice : « Une classification écrite de la caméra SWIR à l’exportation, fournie par le fournisseur, doit être obtenue avant la commande de la maquette » se vérifie par inspection de cette lettre, à l’étape de développement.'),
    mistakes: [
      L('Taking a datasheet line as a classification.', 'Prendre une ligne de fiche technique pour une classification.'),
      L('Finding the permit need at shipment, after the schedule is fixed.', 'Découvrir le besoin d’une licence à l’expédition, une fois le calendrier fixé.'),
    ],
    book: '§2.8', more: 'L1 §8; L1 §11', videos: ['V-SCDF-21'],
  },
  'w4.lic.verify': {
    title: L('Give each regulatory requirement its verification', 'Donner sa vérification à chaque exigence réglementaire'),
    why: L('An obligation becomes a requirement, and a requirement is closed by evidence. Licences, registrations and permits are closed mostly by review of design, analysis and inspection of documents.',
      'Une obligation devient une exigence, et une exigence se clôt par une preuve. Licences, immatriculations et permis se closent surtout par revue de conception, analyse et inspection de documents.'),
    produce: L('A verification entry, or a recorded reason, on every requirement of type regulatory.', 'Une entrée de vérification, ou une raison consignée, sur chaque exigence de type réglementaire.'),
    done: L('Every regulatory requirement says how it will be checked, at which stage and by whom.', 'Chaque exigence réglementaire dit comment, à quelle étape et par qui elle sera vérifiée.'),
    consider: [
      L('Which obligations close before launch, and which only once in orbit (registration, operation under licence)?', 'Quelles obligations se closent avant le lancement, et lesquelles seulement en orbite (immatriculation, exploitation sous licence) ?'),
    ],
    steps: [
      { text: L('Filter the requirements by type regulatory and open each row’s verification.', 'Filtrez les exigences de type réglementaire et ouvrez la vérification de chaque ligne.'), go: 'task' },
      { text: L('Check the matrix filtered by your role.', 'Vérifiez la matrice filtrée par votre rôle.'), go: { level: 4, panel: 'blocks', section: 'matrix' } },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: the re-entry casualty risk of at most 1 in 10 000 is closed by analysis with the debris tool at PDR; the transmitter limits by a test at qualification; the licences by inspection before shipment.',
      'Un raisonnement de l’équipe Northern Fire and Ice : le risque de victimes à la rentrée d’au plus 1 sur 10 000 se clôt par analyse avec l’outil de débris à la PDR ; les limites de l’émetteur par un essai en qualification ; les licences par inspection avant l’expédition.'),
    mistakes: [
      L('Marking a licence requirement done when the application is sent: the evidence is the licence granted.', 'Marquer faite une exigence de licence quand la demande est envoyée : la preuve est la licence accordée.'),
    ],
    book: '§2.5, §14.2', more: 'L1 §1.4, §1.8; D2 §13.3', videos: ['V-SCDF-21', 'V-SCDF-27'],
  },
  'w5.testplan': {
    title: L('Build the test plan and close the gaps', 'Construire le plan d’essais et combler les lacunes'),
    why: L('The verification entries of every role become campaigns: who tests what, on which model, in which order, with which facility. Shared campaigns need every role in them to agree, because one test article and one facility serve them all.',
      'Les entrées de vérification de tous les rôles deviennent des campagnes : qui essaie quoi, sur quel modèle, dans quel ordre, avec quelle installation. Les campagnes partagées demandent l’accord de chaque rôle concerné, car un même article et une même installation les servent toutes.'),
    produce: L('The model philosophy as a team decision, the campaigns grouped, named and ordered, each shared campaign agreed by its roles, and the draft test plan for the PDR.',
      'La philosophie des modèles comme décision d’équipe, les campagnes regroupées, nommées et ordonnées, chaque campagne partagée acceptée par ses rôles, et l’ébauche du plan d’essais pour la PDR.'),
    done: L('The philosophy is recorded, every entry is in a campaign, and every campaign is agreed by the roles in it.', 'La philosophie est consignée, chaque entrée est dans une campagne, et chaque campagne est acceptée par ses rôles.'),
    consider: [
      L('Protoflight or a qualification model: what does the budget allow, and what does a failure on the only flight model cost?', 'Protovol ou modèle de qualification : que permet le budget, et que coûte un échec sur le seul modèle de vol ?'),
      L('Does a functional test bracket each environmental test? Is vibration before thermal vacuum?', 'Un essai fonctionnel encadre-t-il chaque essai d’environnement ? Les vibrations passent-elles avant le vide thermique ?'),
      L('Which facility is booked from outside, and how long before?', 'Quelle installation est réservée à l’extérieur, et combien de temps avant ?'),
    ],
    steps: [
      { text: L('Record the model philosophy with its reason.', 'Consignez la philosophie des modèles avec sa raison.'), go: 'task' },
      { text: L('Ask the tool for groupings, then read them: rename, move entries, split, merge, reorder.', 'Demandez des regroupements à l’outil, puis lisez-les : renommez, déplacez des entrées, scindez, fusionnez, réordonnez.') },
      { text: L('In each shared campaign, each role reads it and agrees. Any later change asks for agreement again.', 'Dans chaque campagne partagée, chaque rôle la lit et donne son accord. Toute modification ultérieure redemande l’accord.') },
      { text: L('Download the draft test plan, read it as a team and correct it before the PDR.', 'Téléchargez l’ébauche du plan d’essais, lisez-la en équipe et corrigez-la avant la PDR.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: a protoflight model that flies, an engineering model on the flat-sat for software and FDIR, breadboards for the payload chain; vibration of the protoflight model before thermal vacuum, each bracketed by a functional test, then the end-to-end test through the ground stations.',
      'Un raisonnement de l’équipe Northern Fire and Ice : un modèle protovol qui vole, un modèle d’ingénierie sur le banc à plat pour le logiciel et la FDIR, des maquettes pour la chaîne charge utile ; vibrations du modèle protovol avant le vide thermique, chacun encadré par un essai fonctionnel, puis l’essai de bout en bout par les stations sol.'),
    mistakes: [
      L('Taking the proposed groupings as the plan: the tool groups by keywords and levels, it does not know your facilities or your schedule.', 'Prendre les regroupements proposés pour le plan : l’outil regroupe par mots-clés et niveaux, il ne connaît ni vos installations ni votre calendrier.'),
      L('A campaign one role agreed for everyone.', 'Une campagne qu’un seul rôle a acceptée pour tous.'),
      L('Qualification placed after acceptance on the same model.', 'La qualification placée après la recette sur le même modèle.'),
    ],
    book: '§14.3, §14.4', more: 'V1 §2.4, §3.1, §4.2; D2 §13.2', videos: ['V-SCDF-27', 'V-CRS-03'],
  },
  'w5.vgaps': {
    title: L('Close the verification gaps before the PDR', 'Combler les lacunes de vérification avant la PDR'),
    why: L('The PDR asks whether every requirement has a method and whether the plan is achievable. A gap found now costs a sentence; found at the PDR it costs a review action.',
      'La PDR demande si chaque exigence a une méthode et si le plan est réalisable. Une lacune trouvée maintenant coûte une phrase ; trouvée à la PDR, elle coûte une action de revue.'),
    produce: L('A matrix with no red line: every requirement verified or with a recorded reason, every test with a success criterion, every must-have need and mission requirement with a path to acceptance or orbit. The PDR checklist reads it.',
      'Une matrice sans ligne rouge : chaque exigence vérifiée ou avec une raison consignée, chaque essai avec un critère de réussite, chaque besoin et chaque exigence de mission essentiels avec un chemin vers la recette ou l’orbite. La liste de contrôle de la PDR la lit.'),
    done: L('No requirement in the matrix shows a gap that stops the PDR line.', 'Aucune exigence de la matrice ne montre une lacune qui bloque la ligne de la PDR.'),
    consider: [
      L('A requirement nobody can verify: rewrite it, or record a waiver with its reason and the risk.', 'Une exigence que personne ne peut vérifier : réécrivez-la, ou consignez une dérogation avec sa raison et le risque.'),
    ],
    steps: [
      { text: L('Open the matrix with “only requirements with gaps” ticked and work through it by role.', 'Ouvrez la matrice avec « seulement les exigences avec des lacunes » coché et traitez-la par rôle.'), go: 'task' },
      { text: L('Record the waivers you decided.', 'Consignez les dérogations que vous avez décidées.') },
    ],
    example: L('One way the Northern Fire and Ice team reasoned: a requirement that said the payload “shall survive the launch environment” was rewritten with the protoflight random level and a functional test before and after, which made it verifiable by test.',
      'Un raisonnement de l’équipe Northern Fire and Ice : une exigence qui demandait que la charge utile « survive à l’environnement du lancement » a été réécrite avec le niveau aléatoire protovol et un essai fonctionnel avant et après, ce qui l’a rendue vérifiable par essai.'),
    mistakes: [
      L('Waiving instead of rewriting a requirement that has no measure.', 'Déroger au lieu de réécrire une exigence qui n’a pas de mesure.'),
    ],
    book: '§14.4, §16.5', more: 'D2 §13.3, §13.5; V1 §2.2, §2.5', videos: ['V-SCDF-27', 'V-CRS-03'],
  },
}
Object.assign(TASK_TEXT, VV_TASK_TEXT)
