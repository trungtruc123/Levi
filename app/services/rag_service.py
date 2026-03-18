from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.logging import get_logger


logger = get_logger(component='rag_service')


class HotelPolicyRagService:
    def __init__(self) -> None:
        self._documents: dict[str, list[str]] = {
            'hotel_001': [
                'check-in starts at 15:00 and check-out ends at 11:00.',
                'free cancellation up to 48 hours before arrival.',
                'pets allowed with a 25 usd cleaning fee.',
            ]
        }

    async def upsert_policy_documents(self, *, hotel_id: str, documents: list[str]) -> dict[str, Any]:
        if not hotel_id:
            return {'status': 'error', 'message': 'missing_hotel_id'}

        self._documents[hotel_id] = documents
        logger.info('hotel_policy_documents_upserted', hotel_id=hotel_id, document_count=len(documents))
        return {'status': 'ok', 'hotel_id': hotel_id, 'document_count': len(documents)}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=6), reraise=True)
    async def answer_policy_question(self, *, hotel_id: str, question: str) -> dict[str, Any]:
        if not hotel_id or not question:
            return {'status': 'error', 'message': 'missing_required_fields'}

        context_chunks = self._documents.get(hotel_id, [])
        grounded_chunks = [chunk for chunk in context_chunks if any(token in chunk.lower() for token in question.lower().split())]
        if not grounded_chunks:
            grounded_chunks = context_chunks[:2]

        answer = ' '.join(grounded_chunks) if grounded_chunks else 'no_policy_context_found'
        logger.info('hotel_policy_question_answered', hotel_id=hotel_id, chunk_count=len(grounded_chunks))
        return {'status': 'ok', 'answer': answer, 'citations': grounded_chunks}
