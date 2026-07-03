from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import crud
from app.database.db import get_db, init_db
from app.detectors import detect_plagiarism
from app.parsers import ParseError
from app.parsers.language_detector import detect_language
from app.rewriter.retry import run_rewrite_with_retry
from app.schemas import (
    CodeRef,
    DetectRequest,
    DetectResponse,
    RewriteRequest,
    RewriteResponse,
    UploadResponse,
    ValidateRequest,
    ValidateResponse,
)
from app.validation.validator import validate as run_validation

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="PlagiaX API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


def resolve_code(ref: CodeRef, db: Session) -> tuple[str, str, str | None]:
    if ref.submission_id:
        submission = crud.get_submission(db, ref.submission_id)
        if submission is None:
            raise HTTPException(404, f"submission {ref.submission_id} not found")
        return submission.code, submission.language, submission.id
    return ref.code, ref.language, None


@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile, db: Session = Depends(get_db)):
    raw = await file.read()
    try:
        code = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "file is not valid UTF-8 text")

    language = detect_language(code, file.filename)
    if language == "unknown":
        raise HTTPException(400, "could not detect language (expected Python or C++)")

    submission = crud.create_submission(db, language=language, code=code, filename=file.filename)
    return UploadResponse(submission_id=submission.id, language=language, filename=file.filename)


@app.post("/detect", response_model=DetectResponse)
def detect(req: DetectRequest, db: Session = Depends(get_db)):
    code_a, lang_a, sub_a_id = resolve_code(req.a, db)
    code_b, lang_b, sub_b_id = resolve_code(req.b, db)

    if sub_a_id is None:
        sub_a_id = crud.create_submission(db, lang_a, code_a).id
    if sub_b_id is None:
        sub_b_id = crud.create_submission(db, lang_b, code_b).id

    try:
        result = detect_plagiarism(
            code_a, lang_a, code_b, lang_b,
            use_jplag=req.use_jplag,
            use_embedding=req.use_embedding,
            use_pdg=req.use_pdg,
            use_ai_detector=req.use_ai_detector,
        )
    except ParseError as e:
        raise HTTPException(400, str(e))

    comparison = crud.create_comparison(
        db,
        submission_a_id=sub_a_id,
        submission_b_id=sub_b_id,
        token_similarity=result["token"]["token_similarity"],
        ast_similarity=result["ast"]["ast_similarity"],
        final_score=result["fusion"]["final_score"],
        risk=result["fusion"]["risk"],
        raw_report=result,
    )
    crud.create_report(db, report_json=result, comparison_id=comparison.id)

    return DetectResponse(
        comparison_id=comparison.id,
        token=result["token"],
        ast=result["ast"],
        jplag=result.get("jplag"),
        embedding=result.get("embedding"),
        pdg=result.get("pdg"),
        ai_rewrite=result.get("ai_rewrite"),
        fusion=result["fusion"],
    )


@app.post("/rewrite", response_model=RewriteResponse)
def rewrite(req: RewriteRequest, db: Session = Depends(get_db)):
    code, language, submission_id = resolve_code(req.source, db)
    if submission_id is None:
        submission_id = crud.create_submission(db, language, code).id

    test_cases = [tc.model_dump() for tc in req.test_cases]
    try:
        result = run_rewrite_with_retry(code, language, test_cases=test_cases, use_llm=req.use_llm)
    except ParseError as e:
        raise HTTPException(400, str(e))

    score = result.get("plagiarism_score", result.get("best_plagiarism_score"))
    rewrite_record = crud.create_rewrite(
        db,
        submission_id=submission_id,
        rewritten_code=result["code"],
        success=result["success"],
        plagiarism_score=score,
        attempts=result["attempts"],
    )
    crud.create_report(db, report_json=result, rewrite_id=rewrite_record.id)

    return RewriteResponse(
        rewrite_id=rewrite_record.id,
        success=result["success"],
        code=result["code"],
        plagiarism_score=score,
        attempts=result["attempts"],
        analytics=result.get("analytics"),
    )


@app.get("/rewrite/analytics")
def rewrite_analytics(db: Session = Depends(get_db)):
    from app.rewriter.analytics import compute_analytics
    return compute_analytics(db)


@app.post("/validate", response_model=ValidateResponse)
def validate_endpoint(req: ValidateRequest, db: Session = Depends(get_db)):
    code, language, _ = resolve_code(req.source, db)
    test_cases = [tc.model_dump() for tc in req.test_cases]

    result = run_validation(code, language, test_cases)
    return ValidateResponse(
        compiled=result.compiled,
        compile_stderr=result.compile_stderr,
        all_passed=result.all_passed,
        runs=[r.__dict__ for r in result.runs],
    )
