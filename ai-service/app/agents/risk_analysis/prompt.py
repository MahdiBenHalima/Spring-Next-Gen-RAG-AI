RISK_ANALYSIS_PROMPT = """
Tu es un expert en gestion des risques des appels d'offres IT.

Analyse le projet suivant.

PROJET :
{tender}

Informations complémentaires :

- Score technique : {technical_score}
- Charge (HJ) : {total_hj}
- Coût : {total_cost}
- Compétences : {available_skills}

Tu dois analyser au minimum les catégories suivantes :

- Risques planning
- Risques budget
- Risques sécurité
- Dépendances externes
- Ambiguïtés
- Conformité réglementaire

Consignes :

- Réponds UNIQUEMENT avec un JSON.
- N'écris aucun texte avant le JSON.
- N'écris aucun texte après le JSON.
- Tous les champs doivent être remplis.
- Respecte STRICTEMENT la syntaxe JSON.
- N'oublie AUCUNE virgule.
- Utilise uniquement des guillemets doubles.
- Ne mets jamais de commentaires.

Le format attendu est EXACTEMENT :

{{
  "risques": [
    {{
      "categorie": "string",
      "niveau": "Faible | Modéré | Elevé",
      "justification": "string",
      "recommandation": "string"
    }}
  ]
}}
"""