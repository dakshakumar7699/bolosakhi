from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from ..services.education_data import NAVIGATION, topics_for

router = APIRouter(prefix="/api", tags=["education"])
LANG_Q = Query("kn", pattern="^(kn|en|hi)$")


@router.get("/education")
def list_topics(language: str = LANG_Q):
    return topics_for(language)


@router.get("/education/{topic_id}")
def get_topic(topic_id: str, language: str = LANG_Q):
    for t in topics_for(language):
        if t["id"] == topic_id:
            return t
    raise HTTPException(404, "Topic not found.")


@router.get("/navigation")
def navigation(language: str = LANG_Q):
    return {key: val[language] for key, val in NAVIGATION.items()}
