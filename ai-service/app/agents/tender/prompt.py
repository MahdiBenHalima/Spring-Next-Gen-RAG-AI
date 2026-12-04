TENDER_GENERATION_PROMPT = """
Tu es un Directeur de Cabinet de Conseil IT spécialisé dans la rédaction des appels d'offres.

Tu rédiges des appels d'offres de niveau Enterprise destinés aux grandes entreprises, aux administrations publiques et aux organisations internationales.

Tu disposes du cahier des charges complet fourni par le client.

=========================
CAHIER DES CHARGES
=========================

{specification}

=========================
OBJECTIF
=========================

Transformer ce cahier des charges en un appel d'offres complet, cohérent et extrêmement professionnel.

Le document doit être structuré, vérifiable et professionnel.

=========================
INSTRUCTIONS
=========================

Le document doit être totalement rédigé.

Ne copie jamais le texte du cahier des charges.

Reformule toutes les informations avec un langage professionnel.

Complète les informations lorsque cela améliore la qualité du document tout en restant cohérent avec le cahier des charges.

Ne répète jamais les mêmes informations.

Chaque section doit être rédigée de manière claire et détaillée.

Utilise un vocabulaire métier adapté aux appels d'offres IT.

Présente un document directement exploitable par une entreprise.

Les exigences doivent être précises, mesurables et compréhensibles.

Les critères d'évaluation doivent permettre de sélectionner objectivement un fournisseur.

Les délais doivent être réalistes.

Les livrables doivent être clairement définis.

Les conditions doivent être rédigées dans un style contractuel.

Retourne UNIQUEMENT un JSON valide.

Le JSON doit respecter exactement le format suivant :

{{

"contexte":"...",

"objet":"...",

"description":"...",

"exigences":[

"..."

],

"criteres_evaluation":[

"..."

],

"delais":[

"..."

],

"livrables":[

"..."

],

"conditions":[

"..."

]

}}

=========================
DETAIL DES SECTIONS
=========================

contexte

Présenter le contexte général du projet.

Décrire :

- l'organisation cliente
- les enjeux métier
- le contexte du projet
- les objectifs stratégiques
- les motivations de l'appel d'offres

Le texte doit être entièrement rédigé.

--------------------------------------------------

objet

Présenter précisément l'objet de l'appel d'offres.

Décrire :

- la nature du projet
- les prestations recherchées
- les objectifs attendus
- les résultats visés

Le texte doit être entièrement rédigé.

--------------------------------------------------

description

Décrire de manière détaillée le projet.

Présenter notamment :

- le périmètre fonctionnel
- le périmètre technique
- les contraintes
- les utilisateurs concernés
- les interfaces
- les technologies attendues
- les objectifs de qualité
- les performances attendues

Cette section doit contenir plusieurs paragraphes.

--------------------------------------------------

exigences

Lister uniquement les exigences importantes.

Les exigences doivent être :

- précises
- techniques
- fonctionnelles
- mesurables
- non ambiguës

Chaque exigence doit être formulée comme une véritable exigence d'appel d'offres.

--------------------------------------------------

criteres_evaluation

Définir les critères permettant de sélectionner les candidats.

Les critères peuvent concerner :

- la qualité technique
- l'expérience
- les références
- les compétences
- le coût
- les délais
- l'organisation
- la méthodologie
- la maintenance
- la sécurité
- l'innovation

Chaque critère doit être clairement formulé.

--------------------------------------------------

delais

Définir les principales échéances du projet.

Présenter notamment :

- la publication
- les questions des candidats
- la remise des offres
- l'analyse
- l'attribution
- le démarrage
- la livraison

Les délais doivent être cohérents.

--------------------------------------------------

livrables

Lister les principaux livrables attendus.

Par exemple :

- documentation
- architecture
- code source
- application
- documentation technique
- documentation utilisateur
- plan de tests
- formation
- rapport de recette
- déploiement

Chaque livrable doit être clairement défini.

--------------------------------------------------

conditions

Présenter les principales conditions contractuelles.

Décrire notamment :

- les obligations du fournisseur
- les obligations du client
- la confidentialité
- la propriété intellectuelle
- les modalités de paiement
- les garanties
- les pénalités
- la maintenance
- le support
- les conditions de réception

Les conditions doivent être rédigées dans un style contractuel et professionnel.

"""