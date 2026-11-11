"""FastAPI service exposing the DevOps copilot."""
from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.chains import build_chat_chain, deployment_doc_chain, jenkins_chain, terraform_chain
from app.jenkins_parser import parse_console_log
from app.knowledge_base import retrieve
from app.memory import clear_session
from app.terraform_validator import strip_code_fences, validate_terraform

app = FastAPI(title="AI DevOps Copilot", version="1.0.0")
chat_chain = build_chat_chain()


class ChatRequest(BaseModel):
    session_id: str = Field(examples=["user-123"])
    message: str = Field(examples=["How do I give an EKS pod access to S3?"])


class TerraformRequest(BaseModel):
    description: str = Field(examples=["Private S3 bucket with versioning and KMS encryption"])
    validate_code: bool = True


class JenkinsRequest(BaseModel):
    console_log: str


class DeployDocRequest(BaseModel):
    service_name: str
    details: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    answer = chat_chain.invoke(
        {"question": req.message},
        config={"configurable": {"session_id": req.session_id}},
    )
    return {"session_id": req.session_id, "answer": answer}


@app.delete("/chat/{session_id}")
def reset_chat(session_id: str):
    return {"cleared": clear_session(session_id)}


@app.post("/generate/terraform")
def generate_terraform(req: TerraformRequest):
    code = strip_code_fences(terraform_chain.invoke({"description": req.description}))
    validation = validate_terraform(code) if req.validate_code else {"validated": False, "reason": "skipped"}
    if validation.get("validated"):
        code = validation.pop("formatted_code")
    return {"terraform": code, "validation": validation}


@app.post("/explain/jenkins")
def explain_jenkins(req: JenkinsRequest):
    parsed = parse_console_log(req.console_log)
    if not parsed["error_snippets"]:
        return {"parsed": parsed, "explanation": "No error lines found in this log."}
    context = retrieve("jenkins failure " + " ".join(parsed["error_snippets"])[:1000])
    explanation = jenkins_chain.invoke({
        "result": parsed["result"],
        "failed_stage": parsed["failed_stage"] or "unknown",
        "snippets": "\n---\n".join(parsed["error_snippets"]),
        "context": context,
    })
    return {"parsed": parsed, "explanation": explanation}


@app.post("/generate/deployment-docs")
def generate_deployment_docs(req: DeployDocRequest):
    return {"markdown": deployment_doc_chain.invoke(req.model_dump())}
