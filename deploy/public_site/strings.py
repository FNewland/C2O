"""The public site's own text, English and International French.

Every key has both languages (tests/test_public_site.py checks it). Text that
the signed-in screens already carry is not repeated here: the lifecycle and
tool names come from sim/tools/portal_catalog.py and its French catalogue,
the worked-example labels from tools/c2o_web/src/c2o_web/i18n.

House style: plain and concrete; no slogans.
"""
from __future__ import annotations

#: The one address the site gives for access questions.
CONTACT = "franz.newland@gmail.com"
CONTACT_NAME = "Franz Newland"

S: dict[str, dict[str, str]] = {
    # frame
    "site.tagline": {"en": "Spacecraft design and operations training",
                     "fr": "Formation en conception et en exploitation de satellites"},
    "skip": {"en": "Skip to content", "fr": "Aller au contenu"},
    "nav.label": {"en": "Main", "fr": "Navigation principale"},
    "nav.home": {"en": "Home", "fr": "Accueil"},
    "nav.tools": {"en": "Tool guide", "fr": "Guide des outils"},
    "nav.example": {"en": "Worked example", "fr": "Exemple traité"},
    "nav.docs": {"en": "Documentation and videos", "fr": "Documentation et vidéos"},
    "nav.books": {"en": "Books", "fr": "Livres"},
    "nav.access": {"en": "Accounts", "fr": "Comptes"},
    "nav.signin": {"en": "Sign in", "fr": "Se connecter"},
    "nav.signin_hint": {"en": "Sign in (C2O account holders)", "fr": "Se connecter (titulaires d'un compte C2O)"},
    "nav.other_lang": {"en": "Français", "fr": "English"},
    "nav.other_lang_label": {"en": "Lire cette page en français", "fr": "Read this page in English"},
    "nav.crumbs": {"en": "You are here", "fr": "Vous êtes ici"},
    "theme.label": {"en": "Theme", "fr": "Thème"},
    "theme.dark": {"en": "Dark", "fr": "Sombre"},
    "theme.light": {"en": "Light", "fr": "Clair"},
    "foot.about": {"en": "C2O, from Concept to Orbit: a teaching platform for spacecraft design and operations.",
                   "fr": "C2O, du concept à l'orbite : une plateforme d'enseignement de la conception et de "
                         "l'exploitation de satellites."},
    "foot.privacy": {"en": "This site sets no cookies and has no tracking. Your theme choice is kept in your own browser.",
                     "fr": "Ce site ne dépose aucun témoin (cookie) et ne fait aucun suivi. Votre choix de thème "
                           "reste dans votre navigateur."},
    "foot.built": {"en": "Built from the C2O repository, commit {commit}.",
                   "fr": "Produit à partir du dépôt C2O, version {commit}."},

    # the contact line (the owner's wording, 2026-12-06)
    "contact.line": {"en": "To use the tools, the design tool or the simulator, contact {name} at {mail}.",
                     "fr": "Pour utiliser les outils, l'outil de conception ou le simulateur, écrivez à {name} "
                           "à l'adresse {mail}."},
    "contact.have_account": {"en": "If you already have a C2O account, sign in at {app}.",
                             "fr": "Si vous avez déjà un compte C2O, connectez-vous à {app}."},

    # home
    "home.title": {"en": "C2O: spacecraft design and operations", "fr": "C2O : conception et exploitation de satellites"},
    "home.lead": {"en": "C2O is a teaching platform for spacecraft design and operations. A team designs a small "
                        "Earth-observation satellite, analyses it subsystem by subsystem, plans its build and its "
                        "tests, prepares it for launch, then flies it from a training mission control. Every tool "
                        "works on the same spacecraft, EOSAT-1.",
                  "fr": "C2O est une plateforme d'enseignement de la conception et de l'exploitation de satellites. "
                        "Une équipe conçoit un petit satellite d'observation de la Terre, l'analyse sous-système par "
                        "sous-système, prépare sa fabrication et ses essais, le prépare au lancement, puis l'exploite "
                        "depuis un centre de contrôle d'entraînement. Tous les outils travaillent sur le même "
                        "satellite, EOSAT-1."},
    "home.cta_example": {"en": "Read the worked example", "fr": "Lire l'exemple traité"},
    "home.cta_tools": {"en": "Open the tool guide", "fr": "Ouvrir le guide des outils"},
    "home.open_h": {"en": "Open to everyone on this site", "fr": "Ouvert à tous sur ce site"},
    "home.open_1": {"en": "The tool guide: what each tool does, what it needs and what it produces.",
                    "fr": "Le guide des outils : ce que fait chaque outil, ce qu'il demande et ce qu'il produit."},
    "home.open_2": {"en": "The EOSAT-1 worked example, read only: every step's case files, approved results, "
                          "charts, approvals and open actions.",
                    "fr": "L'exemple traité EOSAT-1, en lecture seule : les fichiers de cas, les résultats "
                          "approuvés, les graphiques, les approbations et les actions ouvertes de chaque étape."},
    "home.open_3": {"en": "Documentation and course videos cleared for students.",
                    "fr": "La documentation et les vidéos du cours ouvertes aux étudiants."},
    "home.open_4": {"en": "The released books of the open space book series.",
                    "fr": "Les livres parus de la collection ouverte de manuels spatiaux."},
    "home.account_h": {"en": "Needs a C2O account", "fr": "Demande un compte C2O"},
    "home.account_1": {"en": "Running the engineering tools on your own cases.",
                       "fr": "Exécuter les outils d'ingénierie sur vos propres cas."},
    "home.account_2": {"en": "The SpaceCDF design tool.", "fr": "L'outil de conception SpaceCDF."},
    "home.account_3": {"en": "The EOSAT-1 simulator and mission control.",
                       "fr": "Le simulateur EOSAT-1 et le centre de contrôle."},
    "home.lifecycle_lead": {"en": "The seven stages of a mission and the tools in each. Choose a tool to read its guide.",
                            "fr": "Les sept étapes d'une mission et les outils de chacune. Choisissez un outil pour "
                                  "lire son guide."},
    "home.learn_h": {"en": "Read and watch", "fr": "Lire et regarder"},
    "tag.account": {"en": "Account needed to run", "fr": "Compte requis pour l'exécuter"},
    "tag.example": {"en": "In the worked example", "fr": "Dans l'exemple traité"},

    # tool guide
    "tools.title": {"en": "Tool guide", "fr": "Guide des outils"},
    "tools.lead": {"en": "Every C2O tool in the order of the mission lifecycle. Each page says what the tool does, "
                         "what it needs, what it produces and how the EOSAT-1 worked example used it. Reading is "
                         "open to everyone; running a tool needs an account.",
                   "fr": "Tous les outils de C2O dans l'ordre du cycle de vie de la mission. Chaque page dit ce que "
                         "fait l'outil, ce qu'il demande, ce qu'il produit et comment l'exemple traité EOSAT-1 l'a "
                         "utilisé. La lecture est ouverte à tous ; l'exécution d'un outil demande un compte."},
    "tool.does": {"en": "What it does", "fr": "Ce que fait l'outil"},
    "tool.where": {"en": "Where it sits", "fr": "Sa place dans la mission"},
    "tool.stage": {"en": "Stage {n} of 7: {stage}", "fr": "Étape {n} sur 7 : {stage}"},
    "tool.needs": {"en": "What it needs", "fr": "Ce qu'il demande"},
    "tool.produces": {"en": "What it produces", "fr": "Ce qu'il produit"},
    "tool.fed_by": {"en": "Results it uses from", "fr": "Résultats qu'il reprend de"},
    "tool.feeds": {"en": "Results it passes to", "fr": "Résultats qu'il transmet à"},
    "tool.case_inputs": {"en": "A case file in YAML. In the worked example it was seeded with:",
                         "fr": "Un fichier de cas en YAML. Dans l'exemple traité, il a reçu :"},
    "tool.screen_needs": {"en": "A C2O account and, for the operations screens, a running simulator.",
                          "fr": "Un compte C2O et, pour les écrans d'exploitation, un simulateur en marche."},
    "tool.in_example": {"en": "In the worked example", "fr": "Dans l'exemple traité"},
    "tool.not_in_example": {"en": "The worked example has no step for this tool.",
                            "fr": "L'exemple traité n'a pas d'étape pour cet outil."},
    "tool.pictures": {"en": "Pictures from the worked example", "fr": "Images tirées de l'exemple traité"},
    "tool.pictures_note": {"en": "Drawn from the approved run of step {n}. The step page has every check, number and file.",
                           "fr": "Tracées à partir de l'exécution approuvée de l'étape {n}. La page de l'étape donne "
                                 "toutes les vérifications, valeurs et fichiers."},
    "tool.run_h": {"en": "Run it", "fr": "L'exécuter"},
    "tool.run_needs": {"en": "Running this tool on your own case needs a C2O account.",
                       "fr": "Exécuter cet outil sur votre propre cas demande un compte C2O."},
    "tool.open_signed_in": {"en": "Account holders: open {name} after signing in.",
                            "fr": "Titulaires d'un compte : ouvrez {name} après connexion."},
    "tool.screen": {"en": "Screen", "fr": "Écran"},
    "tool.engineering": {"en": "Engineering tool", "fr": "Outil d'ingénierie"},
    "tool.kind": {"en": "Kind", "fr": "Type"},
    "tool.none": {"en": "None in this chain.", "fr": "Aucun dans cette chaîne."},
    "tool.step_link": {"en": "Step {n}: {title}", "fr": "Étape {n} : {title}"},

    # worked example
    "ex.lead_ro": {"en": "This is a read-only copy of the worked example. Loading it into a workspace, running a "
                         "case and comparing your own case with it need an account.",
                   "fr": "Ceci est une copie en lecture seule de l'exemple traité. Le charger dans un espace de "
                         "travail, exécuter un cas et comparer votre propre cas avec lui demandent un compte."},
    "ex.licence": {"en": "The case files and results are published under the MIT licence of the C2O tools.",
                   "fr": "Les fichiers de cas et les résultats sont publiés sous la licence MIT des outils C2O."},
    "ex.verified": {"en": "Every file on these pages was checked against the package manifest (SHA-256) when the site was built.",
                    "fr": "Chaque fichier de ces pages a été vérifié par rapport au manifeste du paquet (SHA-256) "
                          "lors de la production du site."},
    "ex.steps_count": {"en": "Steps", "fr": "Étapes"},
    "ex.open_step": {"en": "Open the step", "fr": "Ouvrir l'étape"},
    "ex.tool_guide": {"en": "Tool guide", "fr": "Guide de l'outil"},
    "ex.prev": {"en": "Previous step", "fr": "Étape précédente"},
    "ex.next": {"en": "Next step", "fr": "Étape suivante"},
    "ex.download_case": {"en": "Download {name}", "fr": "Télécharger {name}"},
    "ex.on_page": {"en": "On this page", "fr": "Sur cette page"},
    "ex.thread_link": {"en": "The whole thread", "fr": "Tout le fil"},
    "ex.no_tool_page": {"en": "recorded by the thread job", "fr": "enregistrée par la tâche du fil"},
    "ex.charts_js": {"en": "The charts need JavaScript. The tables below give the same results.",
                     "fr": "Les graphiques demandent JavaScript. Les tableaux ci-dessous donnent les mêmes résultats."},

    # documentation and videos
    "docs.title": {"en": "Documentation and videos", "fr": "Documentation et vidéos"},
    "docs.lead": {"en": "Course books, workbooks, references and guides cleared for students, as PDF files, and "
                        "the course videos.",
                  "fr": "Les manuels, cahiers d'exercices, références et guides du cours ouverts aux étudiants, en "
                        "PDF, et les vidéos du cours."},
    "docs.cat.textbook": {"en": "Textbooks", "fr": "Manuels"},
    "docs.cat.workbook": {"en": "Workbooks", "fr": "Cahiers d'exercices"},
    "docs.cat.reference": {"en": "References", "fr": "Références"},
    "docs.cat.guide": {"en": "Guides", "fr": "Guides"},
    "docs.pdf": {"en": "PDF, {size}", "fr": "PDF, {size}"},
    "docs.in_en": {"en": "in English", "fr": "en anglais"},
    "docs.in_fr": {"en": "in French", "fr": "en français"},
    "docs.licence": {"en": "Licence: {l}", "fr": "Licence : {l}"},
    "docs.download": {"en": "Download", "fr": "Télécharger"},
    "docs.videos_h": {"en": "Course videos", "fr": "Vidéos du cours"},
    "docs.videos_none": {"en": "No course videos are published on this site yet.",
                         "fr": "Aucune vidéo du cours n'est encore publiée sur ce site."},
    "docs.videos_lead": {"en": "Short walkthroughs of the tools, with captions and transcripts in both languages.",
                         "fr": "De courtes présentations des outils, avec sous-titres et transcriptions dans les deux langues."},
    "docs.week": {"en": "Week {n}", "fr": "Semaine {n}"},
    "docs.any_week": {"en": "Any week", "fr": "Toute semaine"},
    "vid.watch": {"en": "Watch", "fr": "Regarder"},
    "vid.chapters": {"en": "Chapters", "fr": "Chapitres"},
    "vid.downloads": {"en": "Downloads", "fr": "Téléchargements"},
    "vid.transcript": {"en": "Transcript", "fr": "Transcription"},
    "vid.captions": {"en": "Captions (WebVTT)", "fr": "Sous-titres (WebVTT)"},
    "vid.mp4": {"en": "Video file (MP4)", "fr": "Fichier vidéo (MP4)"},
    "vid.cc0": {"en": "Public domain (CC0 1.0): reuse freely.", "fr": "Domaine public (CC0 1.0) : réutilisation libre."},
    "vid.duration": {"en": "{t} min", "fr": "{t} min"},
    "vid.questions": {"en": "The signed-in version asks questions during the video and keeps your answers in your logbook.",
                      "fr": "La version accessible après connexion pose des questions pendant la vidéo et garde vos "
                            "réponses dans votre journal de bord."},
    "vid.other_lang": {"en": "This video is not available in the page language; it plays in English.",
                       "fr": "Cette vidéo n'existe pas dans la langue de la page ; elle est lue en anglais."},
    "vid.all": {"en": "All course videos", "fr": "Toutes les vidéos du cours"},

    # books
    "books.title": {"en": "Books", "fr": "Livres"},
    "books.lead": {"en": "The open space book series. Only released volumes are listed here; a volume's e-book "
                         "appears once it is cleared for download.",
                   "fr": "La collection ouverte de manuels spatiaux. Seuls les volumes parus figurent ici ; le livre "
                         "numérique d'un volume apparaît une fois ouvert au téléchargement."},
    "books.authors": {"en": "Authors", "fr": "Auteurs"},
    "books.langs": {"en": "Languages", "fr": "Langues"},
    "books.date": {"en": "Publication", "fr": "Parution"},
    "books.ebook": {"en": "E-book", "fr": "Livre numérique"},
    "books.download": {"en": "{title}, {language} (PDF, {size})", "fr": "{title}, {language} (PDF, {size})"},
    "books.not_yet": {"en": "Not available here yet.", "fr": "Pas encore disponible ici."},
    "books.lang.en": {"en": "English", "fr": "anglais"},
    "books.lang.fr": {"en": "French", "fr": "français"},

    # accounts page (also IAP's access-denied page)
    "access.title": {"en": "Accounts and sign-in", "fr": "Comptes et connexion"},
    "access.p1": {"en": "The tool guide, the worked example, the documentation and the books on this site are open "
                        "to everyone, without an account.",
                  "fr": "Le guide des outils, l'exemple traité, la documentation et les livres de ce site sont "
                        "ouverts à tous, sans compte."},
    "access.p2": {"en": "The engineering tools, the SpaceCDF design tool, the simulator and mission control run on "
                        "C2O's servers and need a C2O account.",
                  "fr": "Les outils d'ingénierie, l'outil de conception SpaceCDF, le simulateur et le centre de "
                        "contrôle fonctionnent sur les serveurs de C2O et demandent un compte C2O."},
    "access.refused_h": {"en": "Signed in but refused?", "fr": "Connecté mais refusé ?"},
    "access.refused": {"en": "Your account does not have access to that screen. Some screens are for instructors only.",
                       "fr": "Votre compte n'a pas accès à cet écran. Certains écrans sont réservés aux enseignants."},

    # 404
    "nf.title": {"en": "Page not found", "fr": "Page introuvable"},
    "nf.p": {"en": "There is no page at this address.", "fr": "Il n'y a pas de page à cette adresse."},
    "nf.home": {"en": "Go to the home page", "fr": "Aller à la page d'accueil"},
}

#: The ops screens (portal.SERVICES keys) the public guide describes.
SCREEN_KEYS = ("design", "ops", "plan", "radio", "tm", "orbit")


def t(key: str, lang: str, **kw) -> str:
    s = S[key][lang]
    return s.format(**kw) if kw else s
