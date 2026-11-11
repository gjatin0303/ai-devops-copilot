"""All LangChain prompt workflows used by the copilot."""
from __future__ import annotations

from functools import lru_cache

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

from app.config import MODEL_NAME
from app.knowledge_base import retrieve
from app.memory import get_session_history


@lru_cache
def llm(temperature: float = 0.1) -> ChatOpenAI:
    return ChatOpenAI(model=MODEL_NAME, temperature=temperature)


# ---------- 1. Conversational Q&A with RAG + memory ----------
CHAT_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a DevOps copilot for AWS, Terraform, Kubernetes and CI/CD.\n"
     "Use the internal documentation below when it is relevant and mention the source file.\n"
     "If the docs do not cover the question, answer from general best practice and say so.\n"
     "Prefer concrete commands and code snippets.\n\nInternal documentation:\n{context}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])


def build_chat_chain():
    chain = (
        RunnablePassthrough.assign(context=lambda x: retrieve(x["question"]))
        | CHAT_PROMPT
        | llm()
        | StrOutputParser()
    )
    return RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="question",
        history_messages_key="history",
    )


# ---------- 2. Terraform (IaC) generation ----------
TERRAFORM_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You generate production-quality Terraform (HCL) for AWS.\n"
     "Follow the team standards in the context (tags, naming, encryption).\n"
     "Output ONLY valid HCL: include a terraform block with required_providers, variables with "
     "descriptions, and outputs. No explanations outside HCL comments.\n\nStandards:\n{context}"),
    ("human", "{description}"),
])

terraform_chain = (
    RunnablePassthrough.assign(context=lambda x: retrieve("terraform standards " + x["description"]))
    | TERRAFORM_PROMPT
    | llm(0.0)
    | StrOutputParser()
)


# ---------- 3. Jenkins failure explanation ----------
JENKINS_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You explain Jenkins pipeline failures to developers.\n"
     "Return markdown with sections: **What failed**, **Why it failed**, **How to fix**, "
     "**How to prevent**. Be specific to the log; do not invent errors.\n\n"
     "Relevant internal troubleshooting docs:\n{context}"),
    ("human", "Result: {result}\nFailed stage: {failed_stage}\n\nError snippets:\n{snippets}"),
])

jenkins_chain = JENKINS_PROMPT | llm(0.0) | StrOutputParser()


# ---------- 4. Deployment documentation ----------
DEPLOY_DOC_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You write deployment documentation in markdown with sections: Overview, Prerequisites, "
     "Configuration (env vars table), Deployment steps, Verification, Rollback, Contacts. "
     "Only use facts given; mark unknown values as TODO."),
    ("human", "Service: {service_name}\n\nDetails:\n{details}"),
])

deployment_doc_chain = DEPLOY_DOC_PROMPT | llm() | StrOutputParser()
