from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict





class BusinessContextCreate(BaseModel):

    company_name: str

    sector: str

    go_no_go_criteria: str

    available_skills: str

    pricing_policy: str

    risk_policy: str

    min_budget: float

    max_risks: int

    ia_required: bool

    min_technical_score: float

class BusinessContextResponse(BusinessContextCreate):
    id: int

    class Config:
        from_attributes = True



class TenderCreate(BaseModel):
    title: str
    client_name: Optional[str] = None


class Requirement(BaseModel):
    title: str
    description: str
    category: str
    priority: str = Field(
        description="faible | moyenne | élevée | critique"
    )


class ExtractedTenderAnalysis(BaseModel):
    executive_summary: str
    objectives: List[str]
    functional_requirements: List[Requirement]
    technical_requirements: List[Requirement]
    regulatory_constraints: List[str]
    imposed_technologies: List[str]
    deadlines: List[str]
    deliverables: List[str]
    missing_information: List[str]
    ambiguities: List[str]


class TenderQuestionRequest(BaseModel):
    question: str


class ExigenceItem(BaseModel):
    titre: str
    description: str
    categorie: str
    priorite: str


class RequirementsExtractionResult(BaseModel):
    resume_executif: str
    objectifs: List[str]
    exigences_fonctionnelles: List[ExigenceItem]
    exigences_techniques: List[ExigenceItem]
    contraintes_reglementaires: List[str]
    technologies_imposees: List[str]
    delais: List[str]
    livrables: List[str]
    informations_manquantes: List[str]
    ambiguites: List[str]




class SpecificationGenerationRequest(BaseModel):

    model_config = ConfigDict(populate_by_name=True)

    user_need: str = Field(alias="userNeed")

class PlanningItem(BaseModel):
    phase: str
    taches: List[str]


class GeneratedSpecification(BaseModel):
    contexte: str
    objectifs: List[str]
    fonctionnalites: List[str]
    exigences_techniques: List[str]
    contraintes: List[str]
    livrables: List[str]
    planning: List[PlanningItem]
    pdf_path: str | None = None




class TenderGenerationRequest(BaseModel):
    specification: str


class GeneratedTender(BaseModel):
    contexte: str
    objet: str
    description: str
    exigences: list[str]
    criteres_evaluation: list[str]
    delais: list[str]
    livrables: list[str]
    conditions: list[str]
    pdf_path: str | None = None



class TechnicalAnalysisRequest(BaseModel):
    tender: str


class TechnicalAnalysisFeatures(BaseModel):
    complexite_fonctionnelle: str
    complexite_technique: str
    niveau_securite: str
    architecture: str
    nb_integrations: int
    temps_reel: bool
    intelligence_artificielle: bool
    criticite: str
    volume_utilisateurs: int


class TechnicalEvaluationResult(BaseModel):
    score_fonctionnel: float
    score_technique: float
    score_securite: float
    score_architecture: float
    score_integration: float
    score_performance: float
    score_global: float
    commentaire: str


class TechnicalRuleCreate(BaseModel):
    criterion: str
    score: float


class TechnicalRuleResponse(BaseModel):
    id: int
    criterion: str
    score: float

    class Config:
        from_attributes = True




class RequiredRole(BaseModel):

    role: str

    quantity: int = 1

    description: str = ""

    skills: List[str] = []

    experience_general: str | None = None

    experience_specific: str | None = None

    education: str | None = None

    certifications: List[str] = []

    languages: List[str] = []

    # --------------------------------------------------------
    # Valeurs éventuellement présentes dans l'appel d'offres
    # --------------------------------------------------------

    charge_hj: float | None = None

    tjm: float | None = None


class ResourceFeatures(BaseModel):

    frontend: bool = False
    backend: bool = False
    mobile: bool = False
    api_rest: bool = False
    base_donnees: bool = False
    docker: bool = False
    ia: bool = False
    cloud: bool = False
    microservices: bool = False
    reporting: bool = False
    authentification: bool = False
    migration: bool = False
    interfacage: bool = False

    complexite: str = "moyenne"

    required_roles: List[RequiredRole] = Field(
        default_factory=list
    )


class ResourceEstimationRequest(BaseModel):
    tender: str


class ResourceItem(BaseModel):

    role: str

    charge_hj: int

    hj_source: str = "UNKNOWN"

    tjm_source: str = "UNKNOWN"

    daily_rate: float | None = None

    estimated: bool = False

    confidence: float | str | None = None


class ResourceEstimation(BaseModel):

    ressources: list[ResourceItem]

    total_hj: int

    unresolved_roles: list[str] = []

class ResourceRuleCreate(BaseModel):
    role: str
    complexity: str
    hj: float


class ResourceRuleResponse(BaseModel):
    id: int
    role: str
    complexity: str
    hj: float

    class Config:
        from_attributes = True




class DailyRateCreate(BaseModel):
    role: str
    price_per_day: float


class DailyRateResponse(BaseModel):
    id: int
    role: str
    price_per_day: float

    class Config:
        from_attributes = True





class FinancialEstimationRequest(BaseModel):

    tender: str


class FinancialDetail(BaseModel):

    role: str

    hj: int

    daily_rate: float | None = None

    cost: float | None = None


class FinancialEstimation(BaseModel):

    details: list[FinancialDetail]

    subtotal: float

    margin_percent: float

    margin_amount: float

    total: float


    missing_rates: list[str] = []

    is_complete: bool = True



class DailyRateCreate(BaseModel):

    role: str

    price_per_day: float


class DailyRateResponse(BaseModel):

    id: int

    role: str

    price_per_day: float

    class Config:

        from_attributes = True


class BudgetLine(BaseModel):

    role: str

    charge_hj: float

    tjm: float | None = None

    cost: float | None = None

    tjm_source: str = "UNKNOWN"

    estimated: bool = False


class BudgetEstimationRequest(BaseModel):

    tender: str


class BudgetEstimationResult(BaseModel):

    lignes: list[BudgetLine]

    total_cost: float




class RiskItem(BaseModel):

    categorie: str

    niveau: str

    justification: str

    recommandation: str


class RiskAnalysisRequest(BaseModel):

    tender: str

    technical_score: float | None = None

    total_hj: int | None = None

    total_cost: float | None = None

    available_skills: list[str] | None = None


class RiskAnalysisResult(BaseModel):

    risques: list[RiskItem]


class GoNoGoDecisionRequest(BaseModel):

    tender: str

    technical_result: TechnicalEvaluationResult

    resource_result: ResourceEstimation

    budget_result: BudgetEstimationResult

    risk_result: RiskAnalysisResult



class GoNoGoResult(BaseModel):

    decision: str

    score_global: float

    score_technique: float

    total_hj: float

    total_cost: float

    risques_majeurs: List[str]

    points_forts: List[str]

    points_faibles: List[str]

    recommandations: List[str]

    justification: str

class GoNoGoRuleCreate(BaseModel):

    criterion: str

    score: float

    description: str | None = None

class GoNoGoRuleResponse(BaseModel):

    id: int

    criterion: str

    score: float

    description: str | None = None

    class Config:
        from_attributes = True


class GoNoGoReport(BaseModel):

    executive_summary: str

    business_justification: str

    final_recommendation: str


class FinalReportLLMResult(BaseModel):

    cover_page: str = ""

    executive_summary: str = ""

    tender_presentation: str = ""

    requirements_analysis: str = ""

    technical_study: str = ""

    resource_analysis: str = ""

    financial_analysis: str = ""

    risk_analysis: str = ""

    go_no_go_analysis: str = ""

    action_plan: str = ""

    conclusion: str = ""





# ============================================================
# ROI - RETURN ON INVESTMENT
# ============================================================

class ROIRequest(BaseModel):

    mode: str = Field(
        description="DIRECT ou PRODUCTIVITY"
    )

    investment: float = Field(
        description="Coût total de l'investissement initial"
    )

    annual_gains: float | None = Field(
        default=None,
        description="Gains annuels estimés en mode DIRECT"
    )

    hours_saved_per_month: float | None = Field(
        default=None,
        description="Nombre d'heures gagnées par mois en mode PRODUCTIVITY"
    )

    hourly_cost: float | None = Field(
        default=None,
        description="Coût horaire en mode PRODUCTIVITY"
    )


class ROIResponse(BaseModel):

    mode: str

    investment: float

    annual_gains: float

    roi: float

    payback_months: float | None

    analysis: str


class FinalReportRequest(BaseModel):

    tender: str

    technical_result: TechnicalEvaluationResult

    resource_result: ResourceEstimation

    financial_result: FinancialEstimation

    budget_result: BudgetEstimationResult

    risk_result: RiskAnalysisResult

    go_no_go_result: GoNoGoResult

    roi_result: ROIResponse | None = None

class FinalReportResult(BaseModel):

    cover_page: str

    executive_summary: str

    tender_presentation: str

    requirements_analysis: str

    technical_study: str

    resource_analysis: str

    financial_analysis: str

    risk_analysis: str

    go_no_go_analysis: str

    action_plan: str

    conclusion: str

    pdf_path: str | None = None

    technical_result: TechnicalEvaluationResult

    resource_result: ResourceEstimation

    financial_result: FinancialEstimation

    budget_result: BudgetEstimationResult

    risk_result: RiskAnalysisResult

    go_no_go_result: GoNoGoResult

    roi_result: ROIResponse | None = None



class TechnicalAnalysisResponse(BaseModel):

    agent: str

    features: TechnicalAnalysisFeatures

    evaluation: TechnicalEvaluationResult

