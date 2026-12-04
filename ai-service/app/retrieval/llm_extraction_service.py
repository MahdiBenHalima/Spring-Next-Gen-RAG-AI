import json

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.agents.requirements.prompt import EXTRACTION_PROMPT
from app.schemas import ExtractedTenderAnalysis


def get_llm():
    return ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0
    )


def extract_structured_analysis(
    retrieved_context: str,
    business_context: str
) -> ExtractedTenderAnalysis:
    prompt = ChatPromptTemplate.from_template(EXTRACTION_PROMPT)

    chain = prompt | get_llm()

    response = chain.invoke(
        {
            "retrieved_context": retrieved_context,
            "business_context": business_context
        }
    )

    try:
        data = json.loads(response.content)
        return ExtractedTenderAnalysis(**data)

    except Exception as error:
        raise ValueError(
            f"Erreur extraction JSON LLM : {str(error)}"
        )


def ask_llm_with_context(question: str, context: str) -> str:
    llm = get_llm()

    prompt = f"""
Tu es un expert en analyse des appels d'offres.

Réponds uniquement à partir du contexte fourni.
Si l'information n'existe pas dans le contexte, réponds exactement :

Information non trouvée dans le document.

Contexte :
{context}

Question :
{question}

Réponse :
"""

    response = llm.invoke(prompt)

    return response.content