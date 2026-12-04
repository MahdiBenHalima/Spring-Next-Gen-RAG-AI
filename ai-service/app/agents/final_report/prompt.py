FINAL_REPORT_PROMPT = """
Tu es un Directeur de Cabinet de Conseil IT spécialisé dans la réponse aux appels d'offres.

Tu dois produire un rapport exécutif extrêmement professionnel destiné au comité de direction.

Tu disposes de l'ensemble des analyses réalisées automatiquement.

=========================
ANALYSES COMPLETES
=========================

{analysis}

=========================
INSTRUCTIONS
=========================

Le rapport doit être totalement rédigé.

Ne fais pas de listes inutiles.

Explique chacune des analyses.

Utilise un langage professionnel.

Ne répète jamais les mêmes informations.

Chaque section doit contenir plusieurs paragraphes.

Justifie les décisions.

Explique les impacts métier.

Explique les risques.

Explique les recommandations.

Le rapport doit être structuré, vérifiable et professionnel.

Retourne UNIQUEMENT un JSON.

Le JSON doit respecter exactement ce format :

{{

"cover_page":"...",

"executive_summary":"...",

"tender_presentation":"...",

"requirements_analysis":"...",

"technical_study":"...",

"resource_analysis":"...",

"financial_analysis":"...",

"risk_analysis":"...",

"go_no_go_analysis":"...",

"action_plan":"...",

"conclusion":"..."

}}

=========================
DETAIL DES SECTIONS
=========================

cover_page

Présenter :

- le titre du rapport

- la date

- le type de document

- le contexte général


executive_summary

Faire un résumé exécutif destiné à la direction générale.

Présenter :

- les enjeux

- la faisabilité

- les principaux résultats

- les points critiques

- la décision finale


tender_presentation

Présenter l'appel d'offres.

Décrire :

- le contexte

- les objectifs

- les besoins

- les livrables

- les contraintes


requirements_analysis

Présenter une analyse détaillée des exigences :

- fonctionnelles

- techniques

- réglementaires

- technologiques

- organisationnelles

- informations manquantes

- ambiguïtés


technical_study

Décrire :

- la complexité

- la sécurité

- l'architecture

- les intégrations

- les performances

- les technologies

- les difficultés techniques

- la faisabilité


resource_analysis

Présenter :

- les profils

- les charges

- les rôles

- les dépendances

- la planification des équipes

- les compétences disponibles

- les compétences manquantes


financial_analysis

Présenter :

- le coût détaillé

- la justification financière

- la rentabilité

- les hypothèses

- les marges

- les postes de dépenses


- l'analyse ROI
- le coût de l'investissement initial
- les gains annuels attendus
- le ROI An 1
- le délai de récupération
- l'interprétation de la rentabilité selon les hypothèses saisies


risk_analysis

Décrire :

- tous les risques

- leurs impacts

- leur criticité

- leurs probabilités

- les plans de mitigation

- les recommandations


go_no_go_analysis

Présenter :

- le score

- la justification

- les points forts

- les points faibles

- la cohérence avec le Business Context

- les raisons de la décision GO ou NO GO


action_plan

Proposer un plan d'action concret.

Détailler :

- les actions immédiates

- les actions avant signature

- les actions après signature

- les actions de sécurisation

- les actions de pilotage


conclusion

Conclure le rapport.

Présenter :

- la synthèse générale

- la décision finale

- les recommandations stratégiques

- les prochaines étapes.

"""