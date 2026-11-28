from fastapi import APIRouter
from common_functions.questions import generate_questions

question = APIRouter(prefix="/questions",tags=['questions'])

@question.get('/generate')
async def get_question():
    return await generate_questions()
    