import json

from sqlalchemy.orm import Session

from app.models import AIAgentHistory

def save_history(

    db: Session,

    agent_name: str,

    input_type: str | None = None,

    input_text: str | None = None,

    input_json=None,

    input_file_name: str | None = None,

    input_file_path: str | None = None,

    output_json=None,

    output_pdf_path: str | None = None,

    status: str = "SUCCESS",

    error_message: str | None = None

):

    history = AIAgentHistory(

        agent_name=agent_name,

        input_type=input_type,

        input_text=input_text,

        input_json=(
            json.dumps(input_json, ensure_ascii=False, indent=2)
            if input_json is not None
            else None
        ),

        input_file_name=input_file_name,

        input_file_path=input_file_path,

        output_json=(
            json.dumps(output_json, ensure_ascii=False, indent=2)
            if output_json is not None
            else None
        ),

        output_pdf_path=output_pdf_path,

        status=status,

        error_message=error_message

    )

    db.add(history)

    db.commit()

    db.refresh(history)

    return history