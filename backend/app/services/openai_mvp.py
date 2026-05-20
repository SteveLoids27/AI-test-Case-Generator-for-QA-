import base64
import json
import mimetypes
from pathlib import Path

from openai import OpenAI

from app.config import settings


def _client() -> OpenAI:
    provider = settings.llm_provider.strip().lower()
    if provider == "groq":
        key = settings.groq_api_key.strip()
        if not key:
            raise RuntimeError("GROQ_API_KEY is not set")
        return OpenAI(api_key=key, base_url=settings.groq_base_url.strip())

    key = settings.openai_api_key.strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return OpenAI(api_key=key)


def _parse_json(content: str, fallback: dict) -> dict:
    raw = (content or "").strip()
    if not raw:
        return fallback

    # Some providers occasionally wrap JSON in markdown fences.
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return fallback


def _image_data_url(path: Path) -> tuple[str, str]:
    mime, _ = mimetypes.guess_type(path.name)
    if mime not in ("image/png", "image/jpeg", "image/jpg", "image/webp"):
        mime = "image/png"
    raw = path.read_bytes()
    b64 = base64.standard_b64encode(raw).decode("ascii")
    return mime, f"data:{mime};base64,{b64}"


def extract_ui_from_screenshot(image_path: Path) -> dict:
    _, data_url = _image_data_url(image_path)
    client = _client()
    completion = client.chat.completions.create(
        model=settings.vision_model,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You analyze UI screenshots for QA. Return ONLY valid JSON with this shape:\n"
                    '{"page_name": string, "elements": [{"type": string, "label": string, "notes": string|null}], '
                    '"workflows": [{"name": string, "steps": [string]}]}\n'
                    "element types may include: button, input, link, dropdown, checkbox, table, text, image, tab, modal, navigation, other."
                ),
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Analyze this UI screenshot. Identify buttons, inputs, dropdowns, tables, "
                            "and likely user workflows. Be specific with visible labels."
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            },
        ],
        temperature=0.2,
    )
    content = completion.choices[0].message.content or "{}"
    return _parse_json(content, {"page_name": "", "elements": [], "workflows": []})


def generate_test_cases(ui_payload: dict) -> dict:
    client = _client()
    completion = client.chat.completions.create(
        model=settings.text_model,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior QA engineer. Given UI structure and workflows as JSON, "
                    "produce test cases. Return ONLY valid JSON: "
                    '{"test_cases": ['
                    '{"title": string, "priority": "High"|"Medium"|"Low", '
                    '"steps": [string], "expected_result": string, "category": "functional"|"negative"|"edge"|"accessibility"'
                    "}]}"
                ),
            },
            {
                "role": "user",
                "content": (
                    "Generate functional, negative, edge, and accessibility-focused test cases.\n\n"
                    f"INPUT_JSON:\n{json.dumps(ui_payload, ensure_ascii=False)}"
                ),
            },
        ],
        temperature=0.3,
    )
    content = completion.choices[0].message.content or '{"test_cases":[]}'
    return _parse_json(content, {"test_cases": []})


def analyze_screenshot(image_path: Path) -> dict:
    ui = extract_ui_from_screenshot(image_path)
    tests = generate_test_cases(ui)
    return {"ui": ui, "tests": tests}
