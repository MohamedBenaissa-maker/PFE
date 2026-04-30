# Scénario complet d'utilisation — Registre de Production Cimenterie

Ce document déroule une journée type à la cimenterie pour exercer **TOUTES** les fonctionnalités du module — y compris les évolutions Phase 2 (Type Carnet, Rapport Démarré, KPI Heure/Event, Cycle PDCA Deming, drill-down dashboard, filtres date pro, pièces jointes).

Il utilise les utilisateurs démo créés (mot de passe = login).

**Date de référence du scénario** : 05/05/2026 (Ligne 1)

## Vue d'ensemble du parcours

| § | Section | Phase | Acteur principal |
|---|---|---|---|
| 0 | Pré-requis (rotations, silos, **types carnet**, **catalogue KPI**) | 1 + **2** | admin |
| 1 | Poste Matin (registre, événements, KPI Heure, KPI Event, PDF) | 1 + **2** | ahmed → karim |
| 2 | Poste Après-Midi (handover, incident électrique, BT maintenance) | 1 | omar → said |
| 3 | Poste Nuit (déclenchement auto rapport journalier) | 1 | ismail → yassine |
| 4 | Lendemain — Revue Chef de Service | 1 | mservice |
| **4.5** | **Cycle PDCA Deming complet (Plan → Do → Check → Act)** | **2** | **mservice** |
| 5 | Analytique (dashboard temps réel, **drill-down**, **filtres date pro**) | 1 + **2** | tous |
| 6 | Tests règles + ACL Phase 2 | 1 + **2** | tous |
| 7 | Démonstration types d'événements restants | 1 | ahmed |
| 8 | Récapitulatif fonctionnalités | — | — |
| 9 | Troubleshooting | — | — |

---

## 0. Pré-requis (à faire une seule fois, en tant que `admin`)

### 0.1 Générer le planning de rotations (A/B/C/D)
1. Connexion : http://localhost:8077 — `admin` / `admin`
2. **Cimenterie → Planification → Planifier les Rotations**
3. Remplir :
   - Date de Début : **04/05/2026** (un lundi)
   - Nombre de Cycles : **4** (48 jours)
   - Ligne : **Ligne 1**
   - Groupe A commence en : **Matin**
4. **Générer les Rotations**
5. Vérifier : **Planification → Planning Rotations** — on voit 4 × 48 = 192 enregistrements (A, B, C, D × 48 jours)

> **Logique** : chaque groupe fait un cycle de 12 jours (3 Nuit + 3 Matin + 3 Après-Midi + 3 Repos). À chaque instant, 3 groupes sont actifs et 1 au repos.

### 0.2 Créer les silos si absent
(déjà créés via les données d'init, sinon : **Configuration → Silos**)

- Silo CEM I L1 — Ligne 1 — Produit : CEM I 42.5 N — Capacité 5000 t — Seuil 85 %
- Silo CEM II L1 — Ligne 1 — Capacité 4000 t — Seuil 85 %

### 0.3 Créer des Types de Carnet (Phase 2 — Classification registres)

1. **Cimenterie → Configuration → Types de Carnet**
2. Cliquer **Créer** et saisir trois types (vue tree éditable inline) :

| Code | Nom | Catégorie | Description |
|---|---|---|---|
| RES_PROD | Réseau Production | Type Réseau | Registres liés au réseau électrique de production |
| ENT_BROY | Entité Broyage | Type Entité | Suivi de l'entité Broyage de la ligne |
| EQ_FOUR | Équipement Four | Type Équipement | Carnets liés au four rotatif |

> **ACL** : seul **Chef de Service** + Admin peut créer/modifier. Opérateurs et Chef de Poste en lecture seule.

### 0.4 Vérifier le catalogue des Types de KPI (Phase 2 — pré-chargés)

1. **Cimenterie → Configuration → Types de KPI**
2. Vérifier la présence de 8 types pré-chargés (data file `cement_kpi_data.xml`) :

| Code | Nom | Catégorie | Unité | Cible Min | Cible Max |
|---|---|---|---|---|---|
| OEE_GLOBAL | OEE Global | OEE | % | 75 | 100 |
| DISPO | Disponibilité | Disponibilité | % | 85 | 100 |
| PERF | Performance | Performance | % | 80 | 100 |
| QUAL | Taux Qualité | Qualité | % | 95 | 100 |
| PANNE_H | Heures de Panne | Panne | Heures | 0 | 2 |
| CASSE_NB | Nombre de Casses | Casse Machine | Nombre | 0 | 1 |
| PROD_H | Production Horaire | Performance | Tonnes | 90 | 120 |
| ENERGIE | Consommation Énergie | Performance | kWh | 0 | 100 |

> Ces types pilotent les calculs automatiques de `variance_pct` et `status` (OK / Alerte / Critique) dans les saisies KPI horaires et événementielles.

---

## 1. POSTE MATIN (06:00 → 14:00) — Groupe A

### 1.1 Ouverture du registre (opérateur `ahmed` / `ahmed`)

1. Déconnecter admin, se connecter avec `ahmed`
2. **Cimenterie → Registres de Poste → Nouveau Registre**
3. Remplir l'en-tête :
   - Date : **05/05/2026**
   - Type de Poste : **Matin (06h00 - 14h00)**
   - Ligne : **Ligne 1**
   - Groupe : **Groupe A**
   - Chef de Poste : **Karim (Chef Poste A)**
   - Opérateurs : **Ahmed, Ali**
   - Heure Début Poste : **05/05/2026 06:00:00**
   - Heure Fin Poste : **05/05/2026 14:00:00**
   - Équipements du Poste : **BC1, BC2, Four Ligne 1, BK1 Ligne 1**
4. **Bloc « Références Directes » (Phase 2)** :
   - Zone : **Zone Broyage Ligne 1** (filtré automatiquement par ligne)
   - Silo Principal : **Silo CEM I L1** (filtré automatiquement par ligne)
   - Produit Principal : **CEM I 42.5 N**
   - Type Carnet : **EQ_FOUR — Équipement Four**
5. **Bloc « Pièces Jointes » (Phase 2)** :
   - Cliquer sur la zone d'upload, déposer un fichier (ex : photo d'instrument, fiche de consignes scannée, schéma)
   - Le compteur `attachment_count` s'incrémente automatiquement
6. **Sauvegarder** — la référence se génère automatiquement (ex : `REG/2026/05/0001`)
7. **Vérification Phase 2 : Rapport Démarré auto-créé**
   - Aller dans **Rapports → Rapports Journaliers**
   - Constater qu'un nouveau rapport pour 05/05/2026 / Ligne 1 vient d'apparaître en état **Démarré** (badge orange)
   - Le champ `is_started` est à `True` (poste brouillon, pas encore validé)
   - Décoration warning sur la ligne dans la vue tree
8. Retour au registre. Cliquer **Démarrer Poste** — état passe en **En Cours**

### 1.2 Onglet "Consignes" — Lire la passation du poste de nuit

Si le poste de nuit de la veille existait, ses consignes non acquittées apparaîtraient ici. Au premier poste, ce champ est vide. On peut en ajouter une à destination du poste suivant :

- Type : **🔄 Passation de Consigne**
- Priorité : **Important**
- Contenu : « BC1 redémarre en charge partielle ce matin. À surveiller sur la 1ère heure. »

### 1.3 Onglet "Événements Machines" — Saisie temps réel

#### Événement 1 — Arrêt mécanique court sur BC2 (teste la règle IM→sous-type)
- Type : **🔴 Arrêt**
- Équipement : **BC2**
- Date/Heure Début : **05/05/2026 07:15:00**
- Date/Heure Fin : **05/05/2026 07:45:00**
- Type d'Arrêt : **IM – Incident Mécanique**
- Description : « Vibrations excessives sur palier sortie »
- **Tentez de sauvegarder sans sous-type** → message : `Le type d'arrêt 'IM' exige la sélection d'une sous-catégorie d'incident.`
- Sous-Type Incident : **Palier** → enregistrer ✅
- **Règle 7 validée** : IM/IE/IA sans sous-type bloqué

#### Événement 2 — Démarrage du Four (teste champs démarrage)
- Type : **🟢 Démarrage**
- Équipement : **Four Ligne 1**
- Date/Heure Début : **05/05/2026 06:30:00**
- Silo de Stockage Sortie : **Silo Clinker L1** (si configuré)
- Type Produit en Sortie : **Clinker**

#### Événement 3 — Délestage partiel (teste champ délestage)
- Type : **🟡 Délestage**
- Équipement : **Four Ligne 1**
- Début : **08:00** / Fin : **08:30**
- Type Délestage : **Partiel**
- Description : « Consigne réseau ONEE — délestage 30 min »

#### Événement 4 — Tentative de rénassage INTERDIT N → R (teste règle métier)
- Type : **🟣 Rénassage**
- Équipement : **BK1 Ligne 1**
- Produit Avant : **CEM I 42.5 N**
- Produit Après : **CEM I 42.5 R**
- **Sauvegarder** → erreur bloquante : `⛔ Rénassage INTERDIT : Passage N → R non autorisé. La qualité R ne peut être produite qu'après vidange complète du broyeur.`
- **Règle 5 validée** ✅

#### Événement 5 — Vidange obligatoire avant rénassage (teste cause obligatoire)
- Type : **⚪ Vidange**
- Équipement : **BK1 Ligne 1**
- Début : **10:00** / Fin : **10:45**
- **Sauvegarder sans cause** → erreur : `La cause de vidange est obligatoire.`
- Cause Vidange : « Nettoyage avant passage qualité N → R »
- Sauvegarder ✅
- **Règle 6 validée** ✅

#### Événement 6 — Rénassage N → R maintenant autorisé
- Type : **🟣 Rénassage**
- Équipement : **BK1 Ligne 1**
- Début : **10:45** / Fin : **11:00**
- Produit Avant : **CEM I 42.5 N**
- Produit Après : **CEM I 42.5 R**
- Quantité Finale Avant Changement : **45 t**
- Sauvegarder ✅

#### Événement 7 — Test chevauchement temporel (règle 3)
- Ajouter un 2ᵉ arrêt sur **BC2** de **07:30 à 08:00** (chevauche l'événement 1 qui était 07:15-07:45)
- À la soumission de validation : `Chevauchement d'horaires détecté sur BC2 entre 07:15 et 07:30.`
- **Supprimer ce chevauchement** pour continuer. **Règle 3 validée** ✅

### 1.4 Onglet "Production & Stock"

#### Saisies de Production (3 lignes)
| Équipement | Produit | Silo destination | Heures fonct. | Qté produite (t) | Objectif (t) |
|---|---|---|---|---|---|
| BC1 | Farine Crue | Silo farine L1 | 7.5 | 850 | 900 |
| BK1 Ligne 1 | CEM I 42.5 N | Silo CEM I L1 | 4.0 | 290 | 320 |
| BK1 Ligne 1 | CEM I 42.5 R | Silo CEM I L1 | 3.0 | 210 | 240 |

> La colonne **Réalisation (%)** se calcule automatiquement (≈94 %, 91 %, 88 %).

#### Stocks Fin de Poste (par silo)
| Silo | Stock Début (t) | Stock Fin (t) |
|---|---|---|
| Silo farine L1 | 2000 | 2450 |
| Silo CEM I L1 | 3200 | 3700 |
| Silo CEM II L1 | 2100 | 2100 |

> **Variation** se calcule automatiquement. Si un silo dépasse 85 % de sa capacité, il passera en état **warning** sur le tableau de bord.

### 1.4 bis — Saisie KPI Horaire (Phase 2 — Heure Rapport)

> Pour exercer la **méthode Pro Deming** (PDCA), saisir des valeurs KPI heure par heure pendant le poste afin de tracer l'évolution.

1. **Cimenterie → KPI & PDCA Deming → Heure Rapport (KPI Horaires)**
2. Cliquer **Créer**, saisir 4 lignes représentatives du poste Matin :

| Heure | Équipement | Type KPI | Valeur | Statut attendu |
|---|---|---|---|---|
| 07h | BC1 | PROD_H (Production Horaire) | 95 | OK (cible 90-120) |
| 08h | Four Ligne 1 | DISPO (Disponibilité) | 78 | Critique (cible 85-100) |
| 10h | BK1 Ligne 1 | PERF (Performance) | 88 | OK (cible 80-100) |
| 12h | Four Ligne 1 | OEE_GLOBAL | 72 | Alerte (cible 75-100) |

3. Pour chaque ligne :
   - Lier au registre courant via `register_id`
   - Ajouter une **Observation** (texte libre)
   - Le système calcule automatiquement :
     - `variance_pct` (écart vs cible médiane)
     - `status` : OK / Alerte / Critique (couleur ligne en vert / orange / rouge)
4. Vérifier la **vue graph** (basculer en haut à droite) → courbe d'évolution horaire des KPI
5. Vérifier la **vue pivot** : date × heure × valeur

**Phase 2 validée ✅** : KPI horaires fonctionnent avec calcul de statut automatique

### 1.4 ter — Saisie KPI Événementielle (Event Rapport)

> Suite à l'arrêt mécanique sur BC2 (événement 1, IM Palier), créer un KPI événementiel pour tracer la cause racine.

1. **Cimenterie → KPI & PDCA Deming → Event Rapport (KPI Événements)**
2. **Créer** :
   - Événement : sélectionner l'arrêt BC2 du 07:15-07:45
   - Type KPI : **PANNE_H (Heures de Panne)**
   - Valeur : **0.5** (0.5 h de panne, cible max 2 h → status OK)
   - Cause Racine : « Vibrations excessives palier sortie — usure roulement avancée »
   - Action Corrective : « Remplacement roulement BC2 lors du prochain arrêt programmé »
3. Sauvegarder
4. Le système lie automatiquement : `equipment_id`, `register_id`, `event_datetime` (via le related field)

**Event Rapport validée ✅**

### 1.5 Onglet "KPIs du Poste" (lecture seule)

Odoo calcule automatiquement :
- **Production Totale** ≈ 1350 t
- **Temps Arrêt Total** ≈ 0.5 h (arrêt BC2) + 0.75 h (vidange BK1) ≈ 1.25 h
- **Heures Fonctionnement** = 8 − 1.25 = 6.75 h
- **Taux Disponibilité** ≈ 84.4 %
- **OEE** = Disponibilité × Performance × Qualité ≈ 75 – 80 %

### 1.6 Test : Opérateur ne peut pas valider (règle 12)

En tant que `ahmed`, le bouton **Valider** n'apparaît pas (masqué par `groups="group_cement_chef_poste"`).
**Règle 12 validée** ✅

### 1.7 Soumission pour validation

- Cliquer **Soumettre Validation** → état passe en **Validation Chef de Poste**
- Si aucune saisie de production, erreur : `Veuillez saisir au moins une entrée de production avant de soumettre.` (**Règle 1**)

### 1.8 Validation par le Chef de Poste (`karim` / `karim`)

1. Se déconnecter, se connecter `karim`
2. **Registres de Poste → Tous les Registres** (filtrer *Validation Chef de Poste*)
3. Ouvrir le registre Matin
4. Vérifier l'onglet **KPIs du Poste**
5. Cliquer **Valider ✔** → état **Validé**, la signature `Karim (Chef Poste A)` et la date sont enregistrées

### 1.9 Imprimer le PDF du registre

- Menu **Print** (en haut du formulaire) → **Registre de Poste**
- Télécharger le PDF : en-tête avec logo, 7 sections (identification, consignes, événements, production, stocks, KPI, visa)

### 1.10 Vérifier l'évolution du Rapport Journalier (Phase 2)

Après validation Karim du poste Matin :
1. **Rapports → Rapports Journaliers** → ouvrir le rapport 05/05/2026 / Ligne 1
2. État toujours **Démarré** (Après-Midi et Nuit pas encore validés)
3. Le champ `is_started` reste à `True` (au moins un brouillon vit encore, et tous les shifts ne sont pas validés)
4. Filtre **« Démarrés »** dans la search view → ce rapport apparaît
5. À la fin de la chaîne (poste Nuit validé), il passera automatiquement à **Généré** (voir 3.3)

---

## 2. POSTE APRÈS-MIDI (14:00 → 22:00) — Groupe B

### 2.1 Passation de consigne (opérateur `omar` / `omar`)

1. Connexion `omar`
2. **Nouveau Registre** : 05/05/2026, Après-Midi, Ligne 1, Groupe B, Chef Poste : **Said**, Opérateurs : Omar + Reda
3. **Démarrer Poste**
4. Onglet **Consignes** : le système doit afficher (si la feature handover est active) les consignes non acquittées du poste Matin dans **Consignes Reçues (Poste Précédent)**.
   Si la remontée manuelle est requise : ouvrir le registre Matin dans un autre onglet, copier la consigne Karim, la coller ici.
5. Cliquer **Acquitter** sur chaque consigne reçue → l'acquittement enregistre user + date

### 2.2 Événement — Incident électrique majeur (>4h déclenche alerte cron)

- Type : **🔴 Arrêt**
- Équipement : **Four Ligne 1**
- Début : **14:30** / Fin : **19:00** (4h30)
- Type d'Arrêt : **IE – Incident Électrique**
- Sous-Type : **Variateur**
- Description : « Défaut variateur vitesse entraînement four »
- **Créer Bon de Maintenance** : cliquer le bouton action → création automatique `maintenance.request` liée (si le module `maintenance` est installé)

> Le cron **"Alertes Cimenterie (30 min)"** détectera cet arrêt >4h et enverra un email au Chef de Département lors de son prochain tour (si email configuré).

### 2.3 Incident externe (teste description obligatoire)

- Type : **🔴 Arrêt**
- Équipement : **BC1**
- Type : **EU – Externe Usine**
- **Sauvegarder sans description** → erreur : `Le type d'arrêt 'EU' exige une description obligatoire.`
- Description : « Coupure ONEE générale 15 min »
- **Règle 8 validée** ✅

### 2.4 Saisies Production et Stocks

(Similaires au poste Matin, avec valeurs plus faibles car 4h30 d'arrêt Four)

### 2.5 Soumission + validation par `said`

Comme poste 1.

---

## 3. POSTE NUIT (22:00 → 06:00) — Groupe C

### 3.1 Opérateur `ismail` crée le registre

- Date : 05/05/2026 (poste Nuit commence le 05/05 à 22h, se termine le 06/05 à 06h — mais le **champ `date` = 05/05** pour rattacher au bon jour)
- Shift : **Nuit (22h00 - 06h00)**, Groupe C, Chef Poste : **Yassine**, Opérateurs : Ismail + Jamal

### 3.2 Événements + Production

Saisies normales, pas d'incident majeur.

### 3.3 Chef Poste `yassine` valide → DÉCLENCHEMENT AUTOMATIQUE DU RAPPORT JOURNALIER

Dès que `yassine` clique **Valider** sur le registre Nuit, le système vérifie :
- Les 3 shifts (Matin ✅ + Après-Midi ✅ + Nuit ✅) du 05/05 sur la Ligne 1 sont tous **validated**
- Déclenche `_generate_daily_report(date, line)` →
  1. Crée `cement.daily.report` pour (05/05/2026, Ligne 1)
  2. Consolide : production totale, arrêts totaux, OEE moyen, nombre d'incidents
  3. Génère le PDF automatiquement (`action_generate_pdf`)
  4. Envoie email via `email_template_daily_report` au Chef de Service + Chef de Département (followers)
- État du rapport : **generated**
- État des 3 registres : **Rapport Généré**

**Règle 9 validée** ✅

---

## 4. LENDEMAIN — Revue Chef de Service (`mservice` / `mservice`)

### 4.1 Consulter le rapport journalier

1. **Cimenterie → Rapports → Rapports Journaliers**
2. Ouvrir le rapport du 05/05/2026 Ligne 1
3. Vérifier les KPIs consolidés de la journée :
   - Production journalière (somme des 3 postes)
   - Arrêt journalier total
   - OEE moyen jour
   - Nombre d'incidents
   - JSON **downtime_by_type** : `{"IM": 0.5, "IE": 4.5, "EU": 0.25}`
4. Télécharger le PDF consolidé : 7 sections (synthèse, détails par poste, Pareto arrêts, stocks fin de jour, consignes lendemain, visa)

### 4.2 Régénérer un rapport manuellement (wizard)

1. **Rapports → Générer Rapport Journalier**
2. Date : **05/05/2026**, Ligne : **Ligne 1**
3. **Générer le Rapport** → si déjà existant : recalcul + régénération PDF ; sinon création

---

## 4.5 CYCLE PDCA DEMING (Phase 2 — Roue d'amélioration continue)

> Méthode **Pro Deming** complète : Plan → Do → Check → Act. Démontrer un cycle d'amélioration sur le KPI Disponibilité du Four Ligne 1 (vu en alerte critique à 78 % le 05/05).

### 4.5.1 PHASE 1 — PLAN (Planifier l'amélioration)

Connecté en `mservice` (Chef de Service) :

1. **Cimenterie → KPI & PDCA Deming → Cycles PDCA (Roue Deming)**
2. Cliquer **Créer**
3. Remplir l'en-tête :
   - Titre : **Améliorer la disponibilité du Four Ligne 1**
   - Référence : auto (`PDCA/2026/0001`)
   - Ligne : **Ligne 1**
   - Équipement : **Four Ligne 1**
   - KPI Cible : **DISPO (Disponibilité)**
   - Date Début : **06/05/2026**
   - Date Fin Prévue : **31/05/2026**
   - Responsable : **mservice**
4. Onglet **① Plan (Planifier)** :
   - Objectif : « Atteindre une disponibilité Four ≥ 92 % avant fin mai 2026, en réduisant les incidents électriques (variateur) »
   - Valeur Cible : **92** (%)
   - Actions Planifiées :
     ```
     - Audit complet du variateur (semaine 18)
     - Remplacement préventif des composants vieillissants (semaine 19)
     - Mise à jour firmware (semaine 19)
     - Formation opérateurs sur nouveau diagnostic (semaine 20)
     ```
   - Ressources Nécessaires : « 1 électricien spécialisé + 1 ingénieur process + 5 000 € pièces »
5. Sauvegarder → état **Plan**
6. Cliquer **▶ Démarrer DO**
   - Tentative sans objectif/cible → erreur bloquante : `Veuillez compléter l'objectif et la valeur cible avant de démarrer la phase DO.`
   - Avec champs remplis → état passe à **Do**, `do_start_date` auto

### 4.5.2 PHASE 2 — DO (Réaliser)

Onglet **② Do (Réaliser)** :
1. Saisir au fur et à mesure que les actions sont menées :
   - Actions Réalisées :
     ```
     ✅ Audit variateur effectué le 08/05 — diagnostic : usure carte commande
     ✅ Remplacement carte commande + condensateurs le 12/05 (4 h d'arrêt programmé)
     ✅ Firmware v2.4.1 → v2.5.0 le 13/05
     ✅ Formation 4 opérateurs le 14/05 (2 h)
     ```
   - Valeur Réelle Mesurée : **89.5** (%) (constatée sur la période 14/05 → 31/05)
2. Cliquer **✓ Passer à CHECK**
   - Tentative sans actions → erreur : `Veuillez décrire les actions réalisées avant de passer au CHECK.`
   - Avec actions saisies → état **Check**, `do_end_date` auto

### 4.5.3 PHASE 3 — CHECK (Vérifier l'écart)

Onglet **③ Check (Vérifier)** :
1. Les calculs automatiques apparaissent (champs computed) :
   - **Écart (Cible − Réel)** : `92 − 89.5 = 2.5`
   - **Écart (%)** : `(89.5 − 92) / 92 × 100 = -2.7 %`
   - **Taux de Réalisation (%)** : `89.5 / 92 × 100 = 97.3 %` (widget progressbar)
   - **Statut Vérification** : **Réussi** (≥ 95 %)
2. Saisir :
   - Observations : « Amélioration nette de +11.5 points (78 → 89.5 %). Objectif non totalement atteint mais résultat très satisfaisant »
   - Cause Racine (si écart) : « Reste 2.5 % d'écart dû à 2 micro-arrêts programmés non anticipés (maintenance silo) »
3. Cliquer **🔧 Passer à ACT**

### 4.5.4 PHASE 4 — ACT (Standardiser / Améliorer)

Onglet **④ Act (Améliorer)** :
1. Saisir :
   - Actions Correctives :
     ```
     - Inscrire la révision du variateur tous les 6 mois dans le plan de maintenance préventive
     - Stocker en magasin 2 cartes commande de rechange (lead time fournisseur 8 semaines)
     ```
   - Standardisation : « Procédure SOP-FOUR-007 mise à jour et publiée. Checklist de diagnostic intégrée au carnet d'astreinte »
   - Leçons Apprises : « L'audit préventif aurait dû être déclenché 6 mois plus tôt — les premiers symptômes (vibrations carte) étaient consignés dans les KPIs Heure depuis février sans alerte automatique »
2. Cliquer **✅ Terminer** → état **Done**

### 4.5.5 Lancer le cycle suivant (chaînage continu)

1. Sur le cycle terminé, cliquer **🔄 Cycle Suivant**
2. Un nouveau PDCA est créé en automatique :
   - Titre : « Améliorer la disponibilité du Four Ligne 1 (suite) »
   - `plan_target_value` initialisé à **89.5** (la valeur réelle atteinte du cycle précédent)
   - `do_actual_value` réinitialisé à 0
   - État : **Plan**
   - Le champ `act_next_cycle_id` du cycle parent pointe vers ce nouveau cycle
3. La **roue Deming** est en marche : amélioration incrémentale 89.5 → 92 → 95 …

### 4.5.6 Lier des KPI Heure / Event au cycle

1. Retourner sur **Heure Rapport** (saisie KPI horaire)
2. Sur les entrées DISPO du Four Ligne 1, renseigner le champ **Cycle PDCA Lié** : sélectionner le cycle `PDCA/2026/0001`
3. Idem sur les **Event Rapport** liés aux arrêts variateur
4. Retour sur le formulaire du cycle PDCA → onglet **KPIs Liés** :
   - Compteur `hour_entry_count` mis à jour
   - Compteur `event_entry_count` mis à jour
   - Tableau des KPIs horaires + événementiels affiché en lecture seule
5. Le `kanban` (Cycles PDCA → vue kanban) regroupe les cycles par phase (Plan / Do / Check / Act / Done) — vue d'ensemble visuelle de l'amélioration continue sur la cimenterie

**Phase 2 PDCA validée ✅** : workflow Plan-Do-Check-Act fonctionnel avec calculs automatiques, chaînage de cycles, et liens vers les KPIs.

---

## 5. ANALYTIQUE — Tableaux de bord et KPI mensuels

### 5.1 Tableau de bord temps réel

- **Cimenterie → Tableau de Bord KPI** (accessible à tous)
- **8 cartes compteur** (KPI tiles) :
  - Registres en Cours (indigo)
  - Incidents Aujourd'hui (bleu)
  - Production du Jour (vert) — en tonnes
  - Production du Mois (violet)
  - OEE Moyen (cyan) — %
  - Arrêt du Jour (orange) — heures
  - Silos en Alerte (ambre)
  - Silos Pleins (rouge)
- **6 graphiques NVD3** :
  - Production & Arrêts (line chart double axis, 7 derniers jours)
  - OEE par Ligne (bar chart)
  - Arrêts par Type (pie chart, 30 jours)
  - Distribution Événements (pie chart)
  - Niveau des Silos (bar chart, %)
  - Production par Type de Poste (bar chart, Matin/Après-Midi/Nuit)
- **Quickbar (11 liens rapides Phase 2)** : Nouveau Registre / Tous les Registres / Registres du Jour / Rapport du Jour / Analyse Production / Analyse Événements / KPI Équipements / État des Silos / Planning Rotations / Types de Carnet / Configuration

### 5.1 bis — Drill-down interactif (Phase 2 — Relations dynamiques)

> Toutes les **tuiles compteur** et tous les **graphiques** sont cliquables. Au survol, un chevron `›` apparaît + ombre soulevée (cursor pointer).

#### Tester les drill-downs sur les tuiles
| Cliquer sur la tuile | Action attendue |
|---|---|
| Registres en Cours | Liste filtrée `state = in_progress` |
| Incidents Aujourd'hui | Liste filtrée `cement.event` `event_type = arret` |
| Production du Jour | Action « Registres du Jour » |
| Production du Mois | Action « Analyse Production » (graph/pivot) |
| OEE Moyen | Action « KPI Équipements » (kanban) |
| Arrêt du Jour | Action « Analyse Événements » |
| Silos en Alerte | Liste filtrée `cement.silo` `state = warning` |
| Silos Pleins | Liste filtrée `cement.silo` `state = full` |

#### Tester les drill-downs sur les graphiques
| Cliquer sur | Action attendue |
|---|---|
| Une barre de **OEE par Ligne** | Filtrer `cement.kpi.equipment` par cette ligne |
| Une tranche de **Arrêts par Type** | Liste des événements arrêt de ce type |
| Une tranche de **Distribution Événements** | Liste filtrée par type d'événement |
| Une barre de **Niveau Silos** | Ouvrir le silo correspondant |
| Une barre de **Production par Poste** | Registres filtrés par shift_type |

**Phase 2 drill-down validée ✅** : tableau de bord interactif, expérience BI moderne

### 5.2 KPI mensuel par équipement

- **Cimenterie → Analytique KPI → KPI par Équipement** (Chef de Service+)
- Initialement vide. Pour le mois en cours :
  1. Cliquer **Créer** sur un équipement (ex : Four Ligne 1)
  2. Mois : `2026-05`
  3. Sauvegarder
  4. Cliquer **Actualiser** → recalcul de `avg_oee`, `mtbf`, `mttr`, `total_production`, `nb_incidents`, `worst_stop_type` à partir de tous les événements validés du mois
- Le cron mensuel **« Cimenterie : Actualisation KPI Mensuel »** fera ça automatiquement pour le mois précédent le 1er de chaque mois.

### 5.3 Historique événements

- **Analytique KPI → Historique Événements**
- Filtres : par type, par équipement, par ligne, par mois
- Groupe par : type d'arrêt pour analyse Pareto

### 5.4 Filtres date pro + attachments (Phase 2 — Tous les Registres)

> Tester la nouvelle expérience de recherche professionnelle sur la liste des registres.

1. **Cimenterie → Registres de Poste → Tous les Registres**
2. Vue **tree class="o_cement_tree"** avec décorations + colonnes additionnelles :
   - Colonne **Zone** (visible)
   - Colonne **Pièces** = compteur `attachment_count` (icône)
   - Colonne **Disponibilité** + **OEE** en `widget="progressbar"`
   - Aggregations `sum=Total` sur Production et Temps d'arrêt (footer du tableau)
3. Cliquer sur l'icône **🔍 Filtres** (search view) :

#### Filtres rapides date (8 nouveaux filtres Phase 2)
| Filtre | Domaine technique |
|---|---|
| **Aujourd'hui** | `date = today` |
| **Hier** | `date = today - 1` |
| **7 Derniers Jours** | `date >= today - 7` |
| **Cette Semaine** | `date >= début semaine ISO` |
| **Ce Mois** | `date >= 1er du mois` |
| **30 Derniers Jours** | `date >= today - 30` |
| **Ce Trimestre** | `date >= 1er du trimestre` |
| **Cette Année** | `date >= 01/01` |

#### Filtres avancés
- **Mes Registres** : `created_by = uid`
- **Avec Pièces Jointes** : `attachment_count > 0` → ne voit que les registres avec fichiers attachés
- Filtres état : Brouillon / En Cours / Validation Chef / Validés
- Filtres shift : Matin / Après-Midi / Nuit

#### Recherche multi-champ (Phase 2)
La barre de recherche supporte maintenant : nom, date, ligne, chef de poste, groupe, **zone**, **silo**, **produit**, **type carnet**

#### Regroupements
- Par Ligne / Date / Type de Poste / État / Groupe
- **Phase 2** : par Zone, par Type Carnet

**Tester :**
1. Activer **« Cette Semaine »** + **« Avec Pièces Jointes »** + grouper par **Zone**
2. La liste affiche uniquement les registres de la semaine courante avec au moins une pièce jointe, regroupés par zone
3. Le footer agrège la production totale de la sélection courante

## 6. TESTS DE RÈGLES RESTANTS

### 6.1 Quantité négative (règle 10)
- Saisie production avec `quantity_produced = -50` → `La quantité produite ne peut pas être négative.` ✅

### 6.2 Fin < début (règle 2)
- Sur un événement arrêt, mettre end_datetime < start_datetime → `L'heure de fin doit être postérieure à l'heure de début.` ✅

### 6.3 Silo plein > 85 % (alerte)
- Saisir un stock_end qui dépasse 85 % de la capacité → `state = warning` automatique sur le silo ; `state = full` si ≥ 100 %

### 6.4 Chef de Poste ne voit QUE son groupe (règle 11)
- Connecté comme `karim` (Groupe A), ouvrir **Tous les Registres** → ne doit voir QUE les registres où il est Chef de Poste OU où son groupe A figure comme `shift_group_id`

### 6.5 ACL Type Carnet (Phase 2)
- Connecté comme `ahmed` (opérateur), aller dans **Configuration → Types de Carnet** → bouton **Créer** invisible (lecture seule)
- Connecté comme `karim` (Chef Poste), idem → lecture seule
- Connecté comme `mservice` (Chef Service), peut créer / modifier / supprimer
- **Phase 2 ACL validée ✅**

### 6.6 ACL Cycle PDCA (Phase 2)
- Connecté comme `ahmed` (opérateur), **Cycles PDCA** → lecture seule (pas de bouton Créer)
- Connecté comme `karim` (Chef Poste), peut créer + modifier ses cycles
- Connecté comme `mservice` (Chef Service), tous droits + suppression
- **Phase 2 ACL validée ✅**

### 6.7 KPI horaire — calcul de status automatique
- Saisir un KPI hour avec valeur < `target_min × 0.90` → status = **critical**
- Saisir un KPI avec valeur > `target_max × 1.10` → status = **critical**
- Saisir un KPI avec valeur entre target_min × 0.90 et target_min → status = **warning**
- Saisir un KPI avec valeur dans la plage target → status = **ok**
- Décoration de la ligne : vert / orange / rouge selon `status`
- **Phase 2 KPI validée ✅**

### 6.8 PDCA — workflow blocage transitions
- Cycle en état **Plan** sans `plan_objective` → cliquer **Démarrer DO** = erreur
- Cycle en état **Do** sans `do_actions_taken` → cliquer **Passer à CHECK** = erreur
- Bouton **Cycle Suivant** invisible tant que pas en état **Done**
- **Phase 2 workflow validé ✅**

---

## 7. DÉMONSTRATION DES TYPES D'ÉVÉNEMENTS RESTANTS

Pour couvrir la totalité : créer un registre "démo" avec un événement de chaque type :

| Type | Champs spécifiques à remplir |
|---|---|
| 🔴 Arrêt | `stop_type`, `incident_sub_type`, `description` |
| 🟢 Démarrage | `storage_location_id`, `product_out_id` |
| 🟡 Délestage | `delestage_type` (total/partiel) |
| 🔵 En Service | `storage_location_id`, `product_out_id` |
| 🟣 Rénassage | `product_before`, `product_after`, `renassage_qty_finale` |
| ⚪ Vidange | `vidange_cause` |

---

## 8. RÉCAPITULATIF — Fonctionnalités couvertes

### Phase 1 — Cœur fonctionnel
- ✅ État machine 6 états (draft → in_progress → chef_validation → validated → report_generated)
- ✅ Gestion des 4 groupes A/B/C/D avec rotation 12 jours
- ✅ 6 types d'événements machines avec règles métier
- ✅ Règles de validation (9 règles métier)
- ✅ Calcul OEE, MTBF, MTTR, disponibilité
- ✅ Génération PDF par registre (wkhtmltopdf)
- ✅ Consolidation journalière automatique quand 3 shifts validés
- ✅ PDF rapport journalier + notification email
- ✅ Wizard régénération rapport
- ✅ Wizard génération rotations
- ✅ KPI mensuel par équipement + cron automatique
- ✅ Tableau de bord temps réel (8 tuiles + 6 graphiques NVD3)
- ✅ Intégration maintenance.request (création BT)
- ✅ Passation de consigne avec acquittement
- ✅ Sécurité 5 niveaux + record rules
- ✅ Handover consignes entre postes

### Phase 2 — Évolutions PFE avancées
- ✅ **Champs directs sur Registre** : silo_id, zone_id, product_id, notebook_type_id, attachment_ids
- ✅ **Pièces jointes multiples** par registre (widget many2many_binary) avec compteur en colonne
- ✅ **Quickbar Dashboard 11 liens** (Nouveau Registre, Tous les Registres, Rapport du Jour, etc.)
- ✅ **Rapport Démarré** — état intermédiaire `started` auto-créé à la création d'un brouillon
- ✅ **Type Carnet** — modèle `cement.notebook.type` (Réseau / Entité / Équipement / Autre) — admin only
- ✅ **Filtres date pro** — 8 filtres rapides (Aujourd'hui, Hier, 7j, Cette semaine, Ce mois, 30j, Ce trimestre, Cette année)
- ✅ **Filtre « Avec Pièces Jointes »** — `attachment_count > 0`
- ✅ **Recherche élargie** : zone, silo, produit, type carnet
- ✅ **Heure Rapport** — `cement.kpi.hour.entry` (saisie horaire 00h-23h × KPI × valeur × variance × status auto)
- ✅ **Event Rapport** — `cement.kpi.event.entry` (KPI lié à événement machine + cause racine + action corrective)
- ✅ **Catalogue KPI** — `cement.kpi.type` avec 8 types pré-chargés (OEE, Dispo, Perf, Qualité, Panne, Casse, Prod/h, Énergie)
- ✅ **Cycle PDCA Deming** — `cement.pdca.cycle` workflow Plan → Do → Check → Act → Done
  - Calculs auto : variance, % réalisation, status (success / partial / failed)
  - Boutons workflow guardés (validation des transitions)
  - Chaînage de cycles via `act_next_cycle_id`
  - Liens vers KPIs Heure + Event
  - Vues : kanban (par phase) + tree + form
  - Sequence `PDCA/2026/0001`
- ✅ **Drill-down dashboard interactif**
  - 8 tuiles cliquables (cursor pointer + chevron `›`)
  - 5 graphiques cliquables (bar/pie click → action filtrée)
  - Relations dynamiques équipement → événements / silo → produit
- ✅ **Theme global Cimenterie** — UI/UX moderne unifiée sur toutes les vues
  - Navbar gradient indigo `#1E293B → #312E81`
  - Cards rounded 14px, ombres soft, hover lift
  - Boutons gradient indigo/vert/ambre/rouge
  - Notebook tabs avec underline indigo
  - Modals + dropdowns avec ombres et radius
- ✅ **Page Planning Rotations** — design plum-themed dédié (purple `#6B2C5F`)
  - Calendrier sans colonne W (week-number)
  - Event chips solide (12 couleurs distinctes par groupe)
  - Weekend tint subtil
  - Today indicator pill plum

### Modèles ajoutés Phase 2
| Modèle | Description | Records pré-chargés |
|---|---|---|
| `cement.notebook.type` | Type Carnet (classification) | 0 |
| `cement.kpi.type` | Catalogue types de KPI | **8** |
| `cement.kpi.hour.entry` | Saisie KPI horaire | 0 |
| `cement.kpi.event.entry` | Saisie KPI événementielle | 0 |
| `cement.pdca.cycle` | Cycle PDCA Deming | 0 |

### Champs ajoutés sur les modèles existants
| Modèle | Champs Phase 2 |
|---|---|
| `cement.register` | `silo_id`, `zone_id`, `product_id`, `notebook_type_id`, `attachment_ids`, `attachment_count` |
| `cement.daily.report` | état `started`, `is_started` (computed) |

### Menus ajoutés
- **Cimenterie → KPI & PDCA Deming → Heure Rapport** (action_cement_kpi_hour)
- **Cimenterie → KPI & PDCA Deming → Event Rapport** (action_cement_kpi_event)
- **Cimenterie → KPI & PDCA Deming → Cycles PDCA** (action_cement_pdca_cycle)
- **Cimenterie → Configuration → Types de Carnet** (action_cement_notebook_type)
- **Cimenterie → Configuration → Types de KPI** (action_cement_kpi_type)

---

## 9. TROUBLESHOOTING RAPIDE

| Symptôme | Cause probable | Solution |
|---|---|---|
| Erreur accès « record [x], user y » | Record rule trop restrictive | Créer le registre soi-même, ou être Chef de Poste du groupe |
| Bouton Valider invisible | Pas Chef de Poste | Changer d'utilisateur |
| Pas de PDF généré | wkhtmltopdf absent | Vérifier `C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe` |
| Email pas envoyé | SMTP non configuré | **Settings → Technical → Outgoing Mail Servers** |
| Rapport journalier pas créé | Les 3 shifts pas tous validés | Vérifier que Matin + Après-Midi + Nuit sont tous en état *Validé* |
| Cron KPI ne tourne pas | ir.cron désactivé | **Settings → Technical → Scheduled Actions** → activer « Cimenterie : Actualisation KPI Mensuel » |
| **Phase 2 — Rapport Démarré pas créé auto** | Méthode `_ensure_started_report` non déclenchée | Vérifier que `create()` du `cement.register` appelle bien `_ensure_started_report` |
| **Phase 2 — Type Carnet bouton Créer invisible** | ACL en lecture seule pour le rôle | Connecté en `mservice` ou `admin` pour créer |
| **Phase 2 — KPI status reste vide** | `kpi_type_id.target_min` ou `target_max` à 0 | Renseigner les cibles dans le catalogue KPI |
| **Phase 2 — Drill-down dashboard ne marche pas** | Asset bundle obsolète | Purger : shell `env['ir.attachment'].search([('name','ilike','assets_backend')]).unlink()` puis Ctrl+F5 |
| **Phase 2 — Cycle PDCA bloqué en Plan** | `plan_objective` ou `plan_target_value` vide | Compléter la phase Plan avant de cliquer « Démarrer DO » |
| **Phase 2 — Drill-down ouvre vue vide** | Filtre trop strict (label différent du champ) | Vérifier `filterField` dans `_drillDown` du dashboard JS |
| **Phase 2 — Pièce jointe non comptée** | `attachment_count` non recompute | Action serveur : `register.recompute()` ou edit/save le registre |
