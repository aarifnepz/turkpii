"""A tiny FastAPI service that anonymizes text.

pip install turkpii fastapi uvicorn
uvicorn examples.fastapi_app:app --reload

curl -X POST localhost:8000/anonymize -H 'content-type: application/json' \
     -d '{"text": "Ahmet Yılmaz, TC 10000000146", "style": "pseudonym"}'
"""

from typing import Dict, List

from fastapi import FastAPI
from pydantic import BaseModel

from turkpii import Anonymizer

app = FastAPI(title="turkpii")

# Create anonymizers once: loading the NER model is the slow part.
ANONYMIZERS: Dict[str, Anonymizer] = {}


def get_anonymizer(style: str) -> Anonymizer:
    if style not in ANONYMIZERS:
        ANONYMIZERS[style] = Anonymizer(style=style)
    return ANONYMIZERS[style]


class Request(BaseModel):
    text: str
    style: str = "tag"


class Response(BaseModel):
    text: str
    entities: List[dict]
    mapping: Dict[str, str]


@app.post("/anonymize", response_model=Response)
def anonymize(req: Request) -> Response:
    anon = get_anonymizer(req.style)
    result = anon.anonymize(req.text)
    # Pseudonym numbering is shared per style here; call anon.reset() per
    # request (or create one Anonymizer per conversation) if you need
    # numbering to start at 1 for every request.
    return Response(**result.to_dict())
