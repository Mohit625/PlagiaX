from pydantic import BaseModel, model_validator


class CodeRef(BaseModel):
    """A piece of code to operate on: either a stored submission, or raw code + language."""

    submission_id: str | None = None
    code: str | None = None
    language: str | None = None

    @model_validator(mode="after")
    def check_one_source(self):
        if not self.submission_id and not self.code:
            raise ValueError("provide either submission_id or code")
        if self.code and not self.language:
            raise ValueError("language is required when providing raw code")
        return self


class UploadResponse(BaseModel):
    submission_id: str
    language: str
    filename: str | None = None


class DetectRequest(BaseModel):
    a: CodeRef
    b: CodeRef
    use_jplag: bool = True
    use_embedding: bool = True
    use_pdg: bool = True
    use_ai_detector: bool = True


class DetectResponse(BaseModel):
    comparison_id: str
    token: dict
    ast: dict
    jplag: dict | None = None
    embedding: dict | None = None
    pdg: dict | None = None
    ai_rewrite: dict | None = None
    fusion: dict


class TestCase(BaseModel):
    stdin: str = ""


class RewriteRequest(BaseModel):
    source: CodeRef
    use_llm: bool = True
    test_cases: list[TestCase] = []


class RewriteResponse(BaseModel):
    rewrite_id: str
    success: bool
    code: str
    plagiarism_score: float | None
    attempts: list[dict]
    analytics: dict | None = None


class ValidateRequest(BaseModel):
    source: CodeRef
    test_cases: list[TestCase] = []


class ValidateResponse(BaseModel):
    compiled: bool
    compile_stderr: str = ""
    all_passed: bool
    runs: list[dict]
