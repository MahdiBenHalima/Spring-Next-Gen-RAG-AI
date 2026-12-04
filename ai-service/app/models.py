import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, Float, String, Text, DateTime, Boolean , ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base



class BusinessContext(Base):
    __tablename__ = "business_contexts"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    company_name: Mapped[str] = mapped_column(String(255))

    sector: Mapped[str] = mapped_column(String(255))

    go_no_go_criteria: Mapped[str] = mapped_column(Text)

    available_skills: Mapped[str] = mapped_column(Text)

    pricing_policy: Mapped[str] = mapped_column(Text)

    risk_policy: Mapped[str] = mapped_column(Text)



    min_budget: Mapped[float] = mapped_column(
        Float,
        default=0
    )

    max_risks: Mapped[int] = mapped_column(
        Integer,
        default=3
    )

    min_technical_score: Mapped[float] = mapped_column(
        Float,
        default=6
    )

    ia_required: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


class Tender(Base):
    __tablename__ = "tenders"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    title: Mapped[str] = mapped_column(String(255))
    client_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(50),
        default="UPLOADED"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    documents = relationship(
        "TenderDocument",
        back_populates="tender"
    )


class TenderDocument(Base):
    __tablename__ = "tender_documents"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    tender_id: Mapped[str] = mapped_column(
        ForeignKey("tenders.id")
    )

    filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    file_type: Mapped[str] = mapped_column(String(20))
    text_length: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    tender = relationship(
        "Tender",
        back_populates="documents"
    )


class TenderAnalysis(Base):
    __tablename__ = "tender_analyses"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    tender_id: Mapped[str] = mapped_column(
        ForeignKey("tenders.id")
    )

    analysis_json: Mapped[str] = mapped_column(Text)

    model_used: Mapped[str] = mapped_column(
        String(100)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


class TechnicalEvaluation(Base):
    __tablename__ = "technical_evaluations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender_id = Column(
        ForeignKey("tenders.id"),
        nullable=False
    )

    score_methodologie = Column(Float)
    score_organisation = Column(Float)
    score_qualite = Column(Float)
    score_architecture = Column(Float)
    score_securite = Column(Float)
    score_interoperabilite = Column(Float)
    score_scalabilite = Column(Float)
    score_global = Column(Float)

    commentaire = Column(Text)

    tender = relationship("Tender")


class GeneratedSpecification(Base):
    __tablename__ = "generated_specifications"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_need = Column(
        Text,
        nullable=False
    )

    specification_json = Column(
        Text,
        nullable=False
    )


class GeneratedTender(Base):

    __tablename__ = "generated_tenders"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    specification = Column(
        Text,
        nullable=False
    )

    tender_json = Column(
        Text,
        nullable=False
    )

class TechnicalAnalysis(Base):

    __tablename__ = "technical_analysis"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender = Column(
        Text,
        nullable=False
    )

    features_json = Column(
        Text,
        nullable=False
    )

    evaluation_json = Column(
        Text,
        nullable=False
    )

class AIAgentHistory(Base):
        __tablename__ = "ai_agent_history"

        id = Column(
            Integer,
            primary_key=True,
            index=True
        )

        agent_name = Column(
            String(100),
            nullable=False
        )

        input_type = Column(
            String(30),
            nullable=True
        )

        input_text = Column(
            Text,
            nullable=True
        )

        input_json = Column(
            Text,
            nullable=True
        )

        input_file_name = Column(
            String(255),
            nullable=True
        )

        input_file_path = Column(
            Text,
            nullable=True
        )

        output_json = Column(
            Text,
            nullable=True
        )

        output_pdf_path = Column(
            Text,
            nullable=True
        )

        status = Column(
            String(30),
            default="SUCCESS",
            nullable=False
        )

        error_message = Column(
            Text,
            nullable=True
        )

        created_at = Column(
            DateTime,
            default=datetime.utcnow,
            nullable=False
        )

class ResourceEstimation(Base):

    __tablename__ = "resource_estimations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender = Column(
        Text,
        nullable=False
    )

    estimation_json = Column(
        Text,
        nullable=False
    )



class TechnicalRule(Base):

    __tablename__ = "technical_rules"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    criterion = Column(
        String(100),
        nullable=False,
        unique=True
    )

    score = Column(
        Float,
        nullable=False
    )




class ResourceRule(Base):

    __tablename__ = "resource_rules"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    role = Column(
        String(100),
        nullable=False
    )

    complexity = Column(
        String(20),
        nullable=False
    )

    hj = Column(
        Float,
        nullable=False
    )




class DailyRate(Base):

    __tablename__ = "daily_rates"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    role = Column(
        String(100),
        nullable=False,
        unique=True
    )

    price_per_day = Column(
        Float,
        nullable=False
    )



class FinancialEstimation(Base):

    __tablename__ = "financial_estimations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    resource_estimation_json = Column(
        Text,
        nullable=False
    )

    financial_json = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

class BudgetEstimation(Base):

    __tablename__ = "budget_estimations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender = Column(
        Text,
        nullable=False
    )

    budget_json = Column(
        Text,
        nullable=False
    )

class RiskAnalysis(Base):

    __tablename__ = "risk_analysis"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender = Column(
        Text,
        nullable=False
    )

    risks_json = Column(
        Text,
        nullable=False
    )



class GoNoGoRule(Base):

    __tablename__ = "go_no_go_rules"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    criterion = Column(
        String(100),
        unique=True,
        nullable=False
    )

    score = Column(
        Float,
        nullable=False
    )

    description = Column(
        String(500),
        nullable=True
    )

class GoNoGoAnalysis(Base):

    __tablename__ = "go_no_go_analyses"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    tender = Column(
        Text,
        nullable=False
    )

    decision = Column(
        String(20),
        nullable=False
    )

    score_global = Column(
        Float,
        nullable=False
    )

    analysis_json = Column(
        Text,
        nullable=False
    )

class FinalReport(Base):

    __tablename__ = "final_reports"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    tender: Mapped[str] = mapped_column(
        Text
    )

    report_json: Mapped[str] = mapped_column(
        Text
    )

    pdf_path: Mapped[str] = mapped_column(
        Text
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )




class HistoricalProject(Base):

    __tablename__ = "historical_projects"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    project_name: Mapped[str] = mapped_column(
        String(255)
    )

    client_name: Mapped[str] = mapped_column(
        String(255)
    )

    sector: Mapped[str] = mapped_column(
        String(255)
    )

    tender: Mapped[str] = mapped_column(
        Text
    )

    technical_score: Mapped[float] = mapped_column(
        Float
    )

    estimated_hj: Mapped[int] = mapped_column(
        Integer
    )

    estimated_budget: Mapped[float] = mapped_column(
        Float
    )

    estimated_risks: Mapped[int] = mapped_column(
        Integer
    )

    go_no_go: Mapped[str] = mapped_column(
        String(50)
    )

    actual_hj: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    actual_budget: Mapped[float] = mapped_column(
        Float,
        default=0
    )

    actual_duration: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    won_project: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    comments: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    report_pdf: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    report_json: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )