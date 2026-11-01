---
name: qcm-study-quiz
description: Create self-contained HTML study quizzes (QCM) from the user's course material, in the "Billet de Tanger" template v2, following the fixed method in SCHOOL/quiz/README.md. Use when the user says "fais-moi un quiz", "fais-moi un QCM", "QCM <sujet> <n> questions", exam-prep quiz, or asks to create/update a quiz file in the SCHOOL/quiz folder. Handles SQL, PHP, Réseaux or any subject — find the source docs, build questions with hints+explanations, balanced answer positions, and deliver a double-clickable single file.
---

# QCM Study Quiz — méthode imposée

La source de vérité est le fichier `C:\Users\HP\Documents\SCHOOL\quiz\README.md`.
En cas de conflit, le README gagne. Voici le workflow condensé :

## 1. Trouver le contenu d'abord

1. Chercher les PDF/cours du module dans `C:\Users\HP\Documents\SCHOOL\` (ex : `S1-DOCS\...\DATA\`, `Semestre-2\02-PHP-Web\`, `TP1 PHP\`).
2. Chercher les `.sql` et `.php` du TP : utiliser les VRAIES tables / lignes du TP dans les questions (ex : GSR25.sql → `equipements`, `Tanger`), ça ancre la mémoire.
3. Si le sujet est SQL DATA (LDD/LMD/LID/LCD) et que les PDF ne sont pas lisibles (modèle sans PDF), s'appuyer sur la section 4 du README qui contient déjà la matière.
4. Pas de nouveau sujet inventé : les questions portent sur ce qui a ÉTÉ étudié (ex : PHP s'arrête à PDO si l'utilisateur le dit).

## 2. Construire le fichier

1. Copier `C:\Users\HP\Documents\SCHOOL\quiz\template-billet-tanger.html` (template v2 « Billet de Tanger »).
2. Changer UNIQUEMENT : `<title>`, kicker, stamp, `<h1>`, `QUESTIONS`, `LS_KEY`, textes `resMsg`, première ligne `buildSummary`.
3. Emplacement : `C:\Users\HP\Documents\SCHOOL\quiz\<sujet>-quiz.html`, kebab-case.
4. `LS_KEY` : unique par quiz, kebab-underscore + version (`sujet_soustopic_attempts_v1`).

## 3. Rédiger les questions (règles non négociables)

- Langue française, ton direct, exemples des TP réels (Tanger, GSR, EMP/DEPT…).
- Taille : « petit » = 20-25, normal = 30, gros = 40-46 ; défaut ~24 en ~15 min.
- 3 options par défaut, 4 si le piège le mérite.
- **Positions de la bonne réponse équilibrées ⅓ / ⅓ / ⅓** sur les 3 indices (script de rebalance possible).
- Chaque question a `hint` (question socratique, JAMAIS la réponse) et `exp` (règle + piège classique entre parenthèses).
- 4-8 topics stables, préfixe court : `"LDD · CREATE"`, `"PHP · PDO"`…
- Couvrir : définitions, rôles, syntaxe exacte, pièges du cours, 1-2 questions de code « quel ordre pour… ? » si pertinent.

## 4. Valider avant de livrer (checks réels, pas de promesses)

1. Syntaxe JS : extraire le bloc `<script>` et `new Function(js)` — doit parser sans erreur.
2. Compter les questions / hint / exp / `a < opts.length`.
3. **Traque `</script>`** : aucun `</script>` tout seul dans une string JS (options, hints…) — écrire `<\/script>`. C'est déjà cassé une fois : le JS entier s'affichait en texte brut sur la page.
4. Équilibre des positions de réponse : ~⅓ chacune.
5. **Barre de certitude présente** : après le feedback, 3 boutons 😎 Sûr / 🤔 Mitigé / 🎲 Deviné (toujours là,ils alimentent le résumé COPY).
6. Ouvrir le fichier (ou dire à l'utilisateur de double-cliquer) + rappeler : `COPY` à la fin → coller le résumé ici → expliquer les sujets WEAK/SHAKY.

## 5. Après le résultat de l'utilisateur

Quand il colle le résumé COPY : expliquer chaque sujet SHAKY/WEAK une par une, en PRIORISANT les questions taguées `[deviné]` (connaissance fragile) et `[j'étais SÛR ⚠]` (mise à jour nécessaire — le cours ou la compréhension est fausse). Proposer `RETRY MISSED`. Ne pas refaire un nouveau quiz tant que les ratés ne sont pas retry.
