GO_NO_GO_SUMMARY_PROMPT = """
Tu es un directeur avant-vente expert.

Décision :
{decision}

Score :
{score_global}

Score technique :
{score_technique}

Charge :
{total_hj}

Budget :
{total_cost}

Risques :
{risques}

Points forts :
{points_forts}

Points faibles :
{points_faibles}

Produis :

- synthèse exécutive
- justification métier
- recommandation finale

Retourne uniquement un JSON :

{{
    "executive_summary": "",
    "business_justification": "",
    "final_recommendation": ""
}}
"""