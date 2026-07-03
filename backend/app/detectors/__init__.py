from app.detectors.ai_rewrite_detector import ai_rewrite_detect, should_flag_as_plagiarised
from app.detectors.ast_similarity import ast_similarity
from app.detectors.embedding_detector import EmbeddingUnavailable, embedding_similarity
from app.detectors.fusion import fuse
from app.detectors.jplag_detector import JPlagUnavailable, jplag_similarity
from app.detectors.pdg_detector import PDGUnavailable, pdg_similarity
from app.detectors.token_similarity import token_similarity
from app.parsers import parse_code


def detect_plagiarism(
    code_a: str,
    language_a: str,
    code_b: str,
    language_b: str,
    use_jplag: bool = False,
    use_embedding: bool = False,
    use_pdg: bool = False,
    use_ai_detector: bool = False,
) -> dict:
    """Token + AST run unconditionally (fast, free, deterministic — this is the
    path the retry engine calls many times per attempt, so all Phase-2/3
    detectors default to False here to keep retries fast).

    Set use_jplag/use_embedding/use_pdg/use_ai_detector=True for the
    user-facing /detect endpoint where full coverage matters more than latency.
    """
    _, _, gtree_a = parse_code(code_a, language_a)
    _, _, gtree_b = parse_code(code_b, language_b)

    token_result = token_similarity(code_a, language_a, code_b, language_b)
    ast_result = ast_similarity(gtree_a, gtree_b)

    result: dict = {"token": token_result, "ast": ast_result}
    jplag_score = embedding_score = pdg_score = ai_rewrite_score = None

    if use_jplag:
        try:
            jplag_result = jplag_similarity(code_a, language_a, code_b, language_b)
            jplag_score = jplag_result["jplag_similarity"]
            result["jplag"] = jplag_result
        except JPlagUnavailable as e:
            result["jplag"] = {"error": str(e)}

    if use_embedding:
        try:
            embedding_result = embedding_similarity(code_a, language_a, code_b, language_b)
            embedding_score = embedding_result["embedding_similarity"]
            result["embedding"] = embedding_result
        except EmbeddingUnavailable as e:
            result["embedding"] = {"error": str(e)}

    if use_pdg:
        try:
            pdg_result = pdg_similarity(code_a, language_a, code_b, language_b)
            pdg_score = pdg_result["pdg_similarity"]
            result["pdg"] = pdg_result
        except PDGUnavailable as e:
            result["pdg"] = {"error": str(e)}

    fusion_result = fuse(
        token=token_result["token_similarity"],
        ast=ast_result["ast_similarity"],
        jplag=jplag_score,
        embedding=embedding_score,
        pdg=pdg_score,
    )

    if use_ai_detector:
        scores = {
            "token": token_result["token_similarity"],
            "ast": ast_result["ast_similarity"],
            "embedding": embedding_score,
        }
        ai_result = ai_rewrite_detect(code_a, language_a, code_b, language_b, scores=scores)
        ai_rewrite_score = ai_result["ai_rewrite_probability"]

        # The AI rewrite probability feeds into fusion as a direct component
        # AND drives an adaptive decision threshold (lower bar when AI rewrite
        # evidence is strong — see ai_rewrite_detector.should_flag_as_plagiarised).
        if ai_rewrite_score is not None:
            fusion_result = fuse(
                token=token_result["token_similarity"],
                ast=ast_result["ast_similarity"],
                jplag=jplag_score,
                embedding=embedding_score,
                pdg=pdg_score,
                ai_rewrite=ai_rewrite_score,
            )
        result["ai_rewrite"] = ai_result

        final_score = fusion_result["final_score"]
        ai_flagged = should_flag_as_plagiarised(ai_rewrite_score, final_score)
        fusion_result["ai_rewrite_flagged"] = ai_flagged

    result["fusion"] = fusion_result
    return result
