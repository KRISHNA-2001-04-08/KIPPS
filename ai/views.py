from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .models import Conversation, Message, ConversationAnalysis
from .serializers import (
    ConversationUploadSerializer,
    ConversationSerializer,
    ConversationAnalysisSerializer,
)
from .utils import analyze_conversation

class ConversationUploadView(APIView):
    """
    POST /api/conversations/
    """
    def post(self, request):
        serializer = ConversationUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        title = data.get("title", "")
        messages = data["messages"]
        conv = Conversation.objects.create(title=title)
        for m in messages:
            Message.objects.create(conversation=conv, sender=m["sender"], text=m["message"])
        conv_ser = ConversationSerializer(conv)
        return Response(conv_ser.data, status=status.HTTP_201_CREATED)


class AnalyseConversationView(APIView):
    """
    POST /api/analyse/
    optional body: {"conversation_id": <id>}
    """
    def post(self, request):
        conv_id = request.data.get("conversation_id")
        if conv_id:
            try:
                conv = Conversation.objects.get(id=conv_id)
            except Conversation.DoesNotExist:
                return Response({"detail": "Conversation not found."}, status=404)
            messages = list(conv.messages.order_by("created_at").values("sender", "text"))
            msgs = [{"sender": m["sender"], "message": m["text"]} for m in messages]
            result = analyze_conversation(msgs)
            analysis_obj, created = ConversationAnalysis.objects.update_or_create(
                conversation=conv,
                defaults={
                    "clarity_score": result["clarity_score"],
                    "relevance_score": result["relevance_score"],
                    "accuracy_score": result["accuracy_score"],
                    "completeness_score": result["completeness_score"],
                    "empathy_score": result["empathy_score"],
                    "sentiment": result["sentiment"],
                    "fallback_count": result["fallback_count"],
                    "response_time_avg_seconds": result["response_time_avg_seconds"],
                    "escalation_required": result["escalation_required"],
                    "resolution": result["resolution"],
                    "overall_score": result["overall_score"],
                }
            )
            return Response(ConversationAnalysisSerializer(analysis_obj).data)
        else:
            convs = Conversation.objects.filter(analysis__isnull=True).order_by("created_at")
            results = []
            for conv in convs:
                messages = list(conv.messages.order_by("created_at").values("sender", "text"))
                msgs = [{"sender": m["sender"], "message": m["text"]} for m in messages]
                result = analyze_conversation(msgs)
                analysis_obj = ConversationAnalysis.objects.create(
                    conversation=conv,
                    clarity_score=result["clarity_score"],
                    relevance_score=result["relevance_score"],
                    accuracy_score=result["accuracy_score"],
                    completeness_score=result["completeness_score"],
                    empathy_score=result["empathy_score"],
                    sentiment=result["sentiment"],
                    fallback_count=result["fallback_count"],
                    response_time_avg_seconds=result["response_time_avg_seconds"],
                    escalation_required=result["escalation_required"],
                    resolution=result["resolution"],
                    overall_score=result["overall_score"],
                )
                results.append(ConversationAnalysisSerializer(analysis_obj).data)
            return Response(results)


class ReportsListView(generics.ListAPIView):
    queryset = ConversationAnalysis.objects.all().order_by("-created_at")
    serializer_class = ConversationAnalysisSerializer
