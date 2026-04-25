# Scénario complet d'utilisation — Registre de Production Cimenterie

Ce document déroule une journée type à la cimenterie pour exercer TOUTES les fonctionnalités du module. Il utilise les utilisateurs démo créés (mot de passe = login).

**Date de référence du scénario** : 05/05/2026 (Ligne 1)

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
4. **Sauvegarder** — la référence se génère automatiquement (ex : `REG/2026/05/0001`)
5. Cliquer **Démarrer Poste** — état passe en **En Cours**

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

## 5. ANALYTIQUE — Tableaux de bord et KPI mensuels

### 5.1 Tableau de bord temps réel

- **Cimenterie → Tableau de Bord KPI** (accessible à tous)
- Widgets visibles :
  - Registres du Jour
  - KPI Équipements (MTBF, MTTR, disponibilité)
  - Événements arrêts récents
  - État des silos (remplissage %)
  - Planning rotations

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

---

## 6. TESTS DE RÈGLES RESTANTS

### 6.1 Quantité négative (règle 10)
- Saisie production avec `quantity_produced = -50` → `La quantité produite ne peut pas être négative.` ✅

### 6.2 Fin < début (règle 2)
- Sur un événement arrêt, mettre end_datetime < start_datetime → `L'heure de fin doit être postérieure à l'heure de début.` ✅

### 6.3 Silo plein > 85 % (alerte)
- Saisir un stock_end qui dépasse 85 % de la capacité → `state = warning` automatique sur le silo ; `state = full` si ≥ 100 %

### 6.4 Chef de Poste ne voit QUE son groupe (règle 11)
- Connecté comme `karim` (Groupe A), ouvrir **Tous les Registres** → ne doit voir QUE les registres où il est Chef de Poste OU où son groupe A figure comme `shift_group_id`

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
- ✅ Tableau de bord temps réel
- ✅ Intégration maintenance.request (création BT)
- ✅ Passation de consigne avec acquittement
- ✅ Sécurité 5 niveaux + record rules
- ✅ Handover consignes entre postes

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
