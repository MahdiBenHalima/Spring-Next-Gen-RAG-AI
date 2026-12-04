from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.common.pdf_service import generate_pdf

from app.common.history_service import save_history

from app.core.database import get_db
from app.core.config import settings

from app.models import TechnicalAnalysis


from app import models

from app.models import (
    Tender,
    TenderDocument,
    TenderAnalysis,
    TechnicalEvaluation,
)

from app.schemas import (
    TenderCreate,
    TenderQuestionRequest,
    SpecificationGenerationRequest,
    TenderGenerationRequest,
)

from app.retrieval.document_service import save_uploaded_file
from app.retrieval.extraction_service import extract_text
from app.retrieval.chunking_service import create_chunks
from app.retrieval.vector_service import index_chunks
from app.retrieval.rag_service import answer_question_from_tender
from app import models

from app.agents.requirements.service import (
    extract_requirements_agent,
)

from app.agents.specification.service import (
    generate_specification,
)

from app.agents.tender.service import (
    generate_tender,
)

from app.agents.technical.analysis_service import (
    analyze_technical_requirements,
)

from app.agents.technical.scoring_service import (
    compute_technical_score,
)

from app.agents.technical.evaluation_service import (
    compute_scores,
)

from app.schemas import (
    ResourceEstimationRequest,
)

from app.agents.resource_estimation.service import (
    estimate_resources,
)

from app.schemas import (
    FinancialEstimationRequest
)

from app.agents.financial.service import (
    estimate_financial
)

from app.agents.budget_estimation.service import (
    estimate_budget
)

from app.schemas import (
    BudgetEstimationRequest,
    BudgetEstimationResult
)

from app.agents.risk_analysis.service import (
    analyze_risks
)

from app.schemas import (
    RiskAnalysisRequest,
    RiskAnalysisResult
)

from app.schemas import (
    TechnicalAnalysisRequest,
    TechnicalAnalysisResponse
)

router = APIRouter(prefix="/api/v1/tenders", tags=["Tenders"])


@router.post("/")
def create_tender(
    payload: TenderCreate,
    db: Session = Depends(get_db)
):
    tender = Tender(
        title=payload.title,
        client_name=payload.client_name
    )

    db.add(tender)
    db.commit()
    db.refresh(tender)

    return tender


@router.post("/{tender_id}/documents")
async def upload_document(
    tender_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    tender = db.query(Tender).filter(Tender.id == tender_id).first()

    if not tender:
        raise HTTPException(
            status_code=404,
            detail="Appel d'offres introuvable."
        )

    file_path, extension = save_uploaded_file(file)

    text = extract_text(file_path, extension)

    if len(text.strip()) < 100:
        raise HTTPException(
            status_code=400,
            detail="Document non exploitable ou texte insuffisant."
        )

    document = TenderDocument(
        tender_id=tender_id,
        filename=file.filename,
        file_path=file_path,
        file_type=extension,
        text_length=len(text)
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    chunks = create_chunks(
        text=text,
        tender_id=tender_id,
        document_id=document.id
    )

    chunks_count = index_chunks(chunks)

    tender.status = "INDEXED"
    db.commit()

    return {
        "tender_id": tender_id,
        "document_id": document.id,
        "filename": file.filename,
        "text_length": len(text),
        "chunks_count": chunks_count,
        "status": "indexed"
    }


@router.post("/{tender_id}/ask")
def ask_question_about_tender(
    tender_id: str,
    payload: TenderQuestionRequest,
    db: Session = Depends(get_db)
):
    tender = db.query(Tender).filter(Tender.id == tender_id).first()

    if not tender:
        raise HTTPException(
            status_code=404,
            detail="Appel d'offres introuvable."
        )

    result = answer_question_from_tender(
        tender_id=tender_id,
        question=payload.question
    )

    return result


@router.post("/{tender_id}/extract")
def extract_tender_analysis(
    tender_id: str,
    db: Session = Depends(get_db)
):
    tender = db.query(Tender).filter(Tender.id == tender_id).first()

    if not tender:
        raise HTTPException(
            status_code=404,
            detail="Appel d'offres introuvable."
        )

    result = extract_requirements_agent(tender_id=tender_id)

    analysis_record = TenderAnalysis(
        tender_id=tender_id,
        analysis_json=result.model_dump_json(),
        model_used=settings.LLM_MODEL
    )

    db.add(analysis_record)
    tender.status = "REQUIREMENTS_EXTRACTED"
    db.commit()

    return {
        "tender_id": tender_id,
        "agent": "requirements_extraction",
        "result": result
    }


@router.post("/{tender_id}/extract-requirements")
def extract_requirements(
    tender_id: str,
    db: Session = Depends(get_db)
):
    tender = db.query(Tender).filter(Tender.id == tender_id).first()

    if not tender:
        raise HTTPException(
            status_code=404,
            detail="Appel d'offres introuvable."
        )

    result = extract_requirements_agent(tender_id=tender_id)

    analysis_record = TenderAnalysis(
        tender_id=tender_id,
        analysis_json=result.model_dump_json(),
        model_used=settings.LLM_MODEL
    )

    db.add(analysis_record)
    tender.status = "REQUIREMENTS_EXTRACTED"
    db.commit()

    return {
        "tender_id": tender_id,
        "agent": "requirements_extraction",
        "result": result
    }

@router.post("/{tender_id}/evaluate-technical")
def evaluate_technical(
        tender_id: str,
        db: Session = Depends(get_db)
):

    tender = db.query(Tender).filter(
        Tender.id == tender_id
    ).first()

    if not tender:
        raise HTTPException(
            status_code=404,
            detail="Appel d'offres introuvable."
        )

    result = compute_scores(
        tender_id=tender_id
    )

    evaluation = TechnicalEvaluation(

        tender_id=tender_id,

        score_methodologie=result["score_methodologie"],

        score_architecture=result["score_architecture"],

        score_securite=result["score_securite"],

        score_interoperabilite=result["score_interoperabilite"],

        score_scalabilite=result["score_scalabilite"],

        score_global=result["score_global"],

        commentaire="Calcul basé sur la grille métier"

    )

    db.add(evaluation)

    db.commit()

    db.refresh(evaluation)

    return {

        "tender_id": tender_id,

        "agent": "technical_evaluation",

        "result": result

    }
@router.post("/generate-specification")
def generate_specification_endpoint(
    request: SpecificationGenerationRequest,
    db: Session = Depends(get_db)
):

    result = generate_specification(
        request=request,
        db=db
    )

    return {

        "agent": "specification_generation",

        "result": result

    }


@router.post("/generate-tender")
def generate_tender_endpoint(

    request: TenderGenerationRequest,

    db: Session = Depends(get_db)

):

    result = generate_tender(

        request=request,

        db=db

    )

    return {

        "agent": "tender_generation",

        "result": result

    }

@router.post("/generate-tender-from-file")
async def generate_tender_from_file(

    file: UploadFile = File(...),

    db: Session = Depends(get_db)

):

    # Sauvegarde du fichier
    file_path, extension = save_uploaded_file(file)

    # Extraction du texte
    text = extract_text(

        file_path=file_path,

        extension=extension

    )

    request = TenderGenerationRequest(

        specification=text

    )

    # Génération IA
    result = generate_tender(

        request=request,

        db=db,

        input_type="PDF",

        input_file_name=file.filename,

        input_file_path=file_path

    )

    # Historique spécifique au fichier uploadé
    save_history(

        db=db,

        agent_name="tender_generation",

        input_type="PDF",

        input_text=text,

        input_json=request.model_dump(),

        input_file_name=file.filename,

        input_file_path=file_path,

        output_json=result.model_dump(),

        output_pdf_path=None,

        status="SUCCESS"

    )

    return {

        "agent": "tender_generation",

        "filename": file.filename,

        "result": result

    }
@router.post(
    "/analyze-technical",
    response_model=TechnicalAnalysisResponse
)
def analyze_technical_endpoint(
    request: TechnicalAnalysisRequest,
    db: Session = Depends(get_db)
):
    features = analyze_technical_requirements(
        request=request
    )

    evaluation = compute_technical_score(
        db=db,
        features=features
    )

    analysis = TechnicalAnalysis(

        tender=request.tender,

        features_json=features.model_dump_json(indent=2),

        evaluation_json=evaluation.model_dump_json(indent=2)

    )

    db.add(analysis)

    db.commit()

    db.refresh(analysis)

    return TechnicalAnalysisResponse(

        agent="technical_analysis",

        features=features,

        evaluation=evaluation

    )

@router.post("/analyze-technical-file")
async def analyze_technical_file(

    file: UploadFile = File(...),

    db: Session = Depends(get_db)

):

    # Sauvegarde du fichier
    file_path, extension = save_uploaded_file(file)

    # Extraction du texte
    text = extract_text(

        file_path=file_path,

        extension=extension

    )

    if len(text.strip()) < 50:

        raise HTTPException(

            status_code=400,

            detail="Impossible d'extraire le texte du document."

        )

    # Création de la requête IA
    request = TechnicalAnalysisRequest(

        tender=text

    )

    # Analyse IA
    features = analyze_technical_requirements(

        request=request

    )

    # Calcul des scores
    evaluation = compute_technical_score(
        db=db,
        features=features
    )

    # Sauvegarde analyse
    analysis = TechnicalAnalysis(

        tender=text,

        features_json=features.model_dump_json(indent=2),

        evaluation_json=evaluation.model_dump_json(indent=2)

    )

    db.add(analysis)

    db.commit()

    db.refresh(analysis)

    # Génération automatique du rapport PDF
    pdf_path = generate_pdf(

        title="Technical Analysis",

        data=evaluation

    )

    # Historique complet
    save_history(

        db=db,

        agent_name="technical_analysis",

        input_type="PDF",

        input_text=text,

        input_json=request.model_dump(),

        input_file_name=file.filename,

        input_file_path=file_path,

        output_json=evaluation.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    return {

        "agent": "technical_analysis",

        "filename": file.filename,

        "input_pdf": file_path,

        "output_pdf": pdf_path,

        "features": features,

        "evaluation": evaluation

    }

@router.post("/estimate-resources")
def estimate_resources_endpoint(

    request: ResourceEstimationRequest,

    db: Session = Depends(get_db)

):

    result = estimate_resources(

        request=request,

        db=db

    )

    return {

        "agent": "resource_estimation",

        "result": result

    }

@router.post("/estimate-resources-file")
async def estimate_resources_file(

    file: UploadFile = File(...),

    db: Session = Depends(get_db)

):

    # Sauvegarde du document
    file_path, extension = save_uploaded_file(file)

    # Extraction automatique du texte
    text = extract_text(

        file_path=file_path,

        extension=extension

    )

    if len(text.strip()) < 50:

        raise HTTPException(

            status_code=400,

            detail="Impossible d'extraire le texte."

        )

    request = ResourceEstimationRequest(

        tender=text

    )

    result = estimate_resources(

        request=request,

        db=db,

        input_type="PDF",

        input_file_name=file.filename,

        input_file_path=file_path

    )

    return {

        "agent": "resource_estimation",

        "filename": file.filename,

        "result": result

    }

@router.post("/estimate-financial")
def estimate_financial_endpoint(
    request: FinancialEstimationRequest,
    db: Session = Depends(get_db)
):

    result = estimate_financial(
        db=db,
        request=request
    )

    return {

        "agent": "financial_estimation",

        "result": result

    }

@router.post("/estimate-budget")
def estimate_budget_endpoint(
    request: BudgetEstimationRequest,
    db: Session = Depends(get_db)
):

    result = estimate_budget(
        request=request,
        db=db
    )

    return {
        "agent": "budget_estimation",
        "result": result
    }

@router.post(
    "/estimate-budget-file",
    response_model=BudgetEstimationResult
)
def estimate_budget_file_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    content = file.file.read()

    tender_text = content.decode(
        "utf-8",
        errors="ignore"
    )

    return estimate_budget(

        request=BudgetEstimationRequest(
            tender=tender_text
        ),

        db=db,

        input_type="FILE",

        input_file_name=file.filename

    )

@router.post("/analyze-risks")
def analyze_risks_endpoint(
    request: RiskAnalysisRequest,
    db: Session = Depends(get_db)
):

    result = analyze_risks(
        request=request,
        db=db
    )

    return {
        "agent": "risk_analysis",
        "result": result
    }

@router.post(
    "/analyze-risks-file",
    response_model=RiskAnalysisResult
)
def analyze_risks_file_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    content = file.file.read()

    tender_text = content.decode(
        "utf-8",
        errors="ignore"
    )

    return analyze_risks(

        request=RiskAnalysisRequest(
            tender=tender_text
        ),

        db=db,

        input_type="FILE",

        input_file_name=file.filename

    )