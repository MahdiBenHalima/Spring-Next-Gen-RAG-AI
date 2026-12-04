import json

from langchain_core.prompts import ChatPromptTemplate

from app.agents.requirements.prompt import EXTRACTION_PROMPT
from app.schemas import RequirementsExtractionResult
from app.retrieval.llm_extraction_service import get_llm
from app.retrieval.rag_service import retrieve_relevant_chunks


REQUIREMENTS_QUERY = """
Extraire les objectifs, exigences fonctionnelles, exigences techniques,
technologies imposées, contraintes réglementaires, délais, livrables,
informations manquantes et ambiguïtés de l'appel d'offres.
"""


def clean_llm_json_response(content: str) -> str:
    content = content.strip()

    if content.startswith("```json"):
        content = content.replace("```json", "", 1)

    if content.startswith("```"):
        content = content.replace("```", "", 1)

    if content.endswith("```"):
        content = content[:-3]

    return content.strip()


def extract_requirements_agent(tender_id: str) -> RequirementsExtractionResult:
    context = retrieve_relevant_chunks(
        tender_id=tender_id,
        question=REQUIREMENTS_QUERY,
        k=8
    )

    prompt = ChatPromptTemplate.from_template(EXTRACTION_PROMPT)

    chain = prompt | get_llm()

    response = chain.invoke(
        {
            "business_context": "Contexte entreprise déjà enregistré dans la plateforme.",
            "retrieved_context": context
        }
    )

    try:
        cleaned_content = clean_llm_json_response(response.content)
        data = json.loads(cleaned_content)
        return RequirementsExtractionResult(**data)

    except Exception as error:
        raise ValueError(
            f"Erreur JSON dans l'agent extraction exigences : {error}"
        )