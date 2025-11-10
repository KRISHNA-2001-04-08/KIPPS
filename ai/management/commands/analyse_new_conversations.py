from django.core.management.base import BaseCommand
from ai.models import Conversation, ConversationAnalysis
from ai.utils import analyze_conversation

class Command(BaseCommand):
    help = "Analyze all conversations that don't yet have an analysis."

    def handle(self, *args, **options):
        convs = Conversation.objects.filter(analysis__isnull=True).order_by("created_at")
        total = convs.count()
        self.stdout.write(f"Found {total} conversations to analyze.")
        for conv in convs:
            messages = list(conv.messages.order_by("created_at").values("sender", "text"))
            msgs = [{"sender": m["sender"], "message": m["text"]} for m in messages]
            result = analyze_conversation(msgs)
            ConversationAnalysis.objects.create(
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
            self.stdout.write(f"Analyzed conversation {conv.id} -> score {result['overall_score']}")
        self.stdout.write("Done.")
