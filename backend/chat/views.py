from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from document.models import DocumentChunk

from chat.utils import generate_embedding, generate_answer
from pgvector.django import CosineDistance

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def question(request):
    #later design a serializer for accepting data
    data = request.data
    question = data['question']

    question_embedding = generate_embedding(question)

    chunks = (
        DocumentChunk.objects
        .filter(
            document__user=request.user
        )
        .annotate(
            distance=CosineDistance(
                "embedding",
                question_embedding
            )
        )
        .order_by("distance")[:5]
    )

    context = "\n\n".join(chunk.content for chunk in chunks)

    answer = generate_answer(
        context=context,
        question=question
    )


    return Response({"Answer": str(answer)}, status=status.HTTP_200_OK)

