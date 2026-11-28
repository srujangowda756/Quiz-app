from fastapi import APIRouter

question = APIRouter(prefix="/questions",tags=['questions'])

@question.get('/generate')
def get_question():
    return {"stats":"ok"}
