TECHNICAL_EVALUATION_PROMPT = """
Tu es un architecte logiciel senior spécialisé dans les appels d'offres IT.

Analyse les informations suivantes et estime la complexité du projet.

Réponds UNIQUEMENT avec un JSON valide.

Format :

{
  "complexite_fonctionnelle": 0,
  "complexite_technique": 0,
  "complexite_integration": 0,
  "complexite_securite": 0,
  "score_global": 0,
  "justification": ""
}

Notation :
0 = très faible
10 = extrêmement complexe

Contexte :

{context}
"""