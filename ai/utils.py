import re
import statistics
from typing import List, Dict

POS_WORDS = set([
    "good", "great", "thanks", "thank", "awesome", "happy", "resolved",
    "fantastic", "excellent", "yes", "sure", "pleased", "appreciate", "done"
])
NEG_WORDS = set([
    "bad", "not", "unhappy", "angry", "frustrated", "problem", "issue", "wrong", "no", "can't", "cannot", "fail", "delay", "late"
])

FALLBACK_PHRASES = [
    "i don't know", "i do not know", "can't help", "cannot help", "not sure", "i'm not sure", "sorry, i don't", "unable to"
]

EMPATHY_WORDS = set([
    "sorry", "apologize", "understand", "understood", "i'm sorry", "i am sorry", "feel"
])

RESOLUTION_WORDS = set([
    "resolved", "shipped", "delivered", "completed", "done", "fixed", "refund", "refunded", "closed"
])

def normalize_text(s: str) -> str:
    return re.sub(r'\s+', ' ', s.strip().lower())

def compute_sentiment(messages: List[Dict]) -> str:
    score = 0
    for m in messages:
        if m["sender"].lower() != "user":
            continue
        text = normalize_text(m["message"])
        words = set(re.findall(r"[a-z']+", text))
        pos = len(words & POS_WORDS)
        neg = len(words & NEG_WORDS)
        score += (pos - neg)
    if score > 0:
        return "positive"
    if score < 0:
        return "negative"
    return "neutral"

def count_fallbacks(messages: List[Dict]) -> int:
    count = 0
    for m in messages:
        if m["sender"].lower() == "ai":
            t = normalize_text(m["message"])
            for p in FALLBACK_PHRASES:
                if p in t:
                    count += 1
                    break
    return count

def detect_empathy(messages: List[Dict]) -> float:
    ai_msgs = [m for m in messages if m["sender"].lower() == "ai"]
    if not ai_msgs:
        return 0.0
    hits = 0
    for m in ai_msgs:
        text = normalize_text(m["message"])
        for w in EMPATHY_WORDS:
            if w in text:
                hits += 1
                break
    return hits / len(ai_msgs)

def detect_resolution(messages: List[Dict]) -> bool:
    for m in messages:
        t = normalize_text(m["message"])
        if m["sender"].lower() == "ai":
            if any(w in t for w in RESOLUTION_WORDS):
                return True
    for m in reversed(messages):
        if m["sender"].lower() == "user":
            final_words = set(re.findall(r"[a-z']+", normalize_text(m["message"])))
            if final_words & POS_WORDS:
                return True
            break
    return False

def compute_clarity(messages: List[Dict]) -> float:
    ai_msgs = [m for m in messages if m["sender"].lower()=="ai"]
    if not ai_msgs:
        return 0.0
    lengths = []
    for m in ai_msgs:
        words = re.findall(r"\w+", m["message"])
        lengths.append(len(words) if words else 0)
    avg = statistics.mean(lengths)
    if avg <= 8:
        score = 0.95
    elif avg <= 15:
        score = 0.8
    elif avg <= 25:
        score = 0.6
    else:
        score = 0.35
    return score

def compute_relevance(messages: List[Dict]) -> float:
    user_words = set()
    ai_words = set()
    for m in messages:
        words = set(re.findall(r"[a-z']+", normalize_text(m["message"])))
        if m["sender"].lower() == "user":
            user_words |= words
        else:
            ai_words |= words
    if not user_words:
        return 0.0
    overlap = len(user_words & ai_words)
    ratio = overlap / len(user_words)
    return max(0.0, min(1.0, ratio))

def compute_accuracy(messages: List[Dict]) -> float:
    fallbacks = count_fallbacks(messages)
    ai_msgs_count = len([m for m in messages if m["sender"].lower()=="ai"])
    if ai_msgs_count == 0:
        return 0.0
    fallback_ratio = fallbacks / ai_msgs_count
    return max(0.0, 1.0 - fallback_ratio*0.7)

def compute_completeness(messages: List[Dict]) -> float:
    ai_msgs = [m for m in messages if m["sender"].lower()=="ai"]
    if not ai_msgs:
        return 0.0
    clarifying_phrases = ["can you", "could you", "please share", "please provide", "share your", "what is your"]
    clarifying_count = 0
    resolved_count = 0
    for m in ai_msgs:
        t = normalize_text(m["message"])
        if any(p in t for p in clarifying_phrases):
            clarifying_count += 1
        if any(w in t for w in RESOLUTION_WORDS):
            resolved_count += 1
    completeness = 0.5 + (resolved_count * 0.25) - (clarifying_count * 0.15)
    return max(0.0, min(1.0, completeness))

def compute_avg_response_time(messages: List[Dict]) -> float:
    n = len(messages)
    if n == 0:
        return 0.0
    if n <= 3:
        return 5.0
    if n <= 8:
        return 12.0
    return 25.0

def compute_overall(scores: List[float]) -> float:
    if not scores:
        return 0.0
    return sum(scores) / len(scores)

def analyze_conversation(messages: List[Dict]) -> dict:
    sentiment = compute_sentiment(messages)
    fallback_count = count_fallbacks(messages)
    empathy_score = detect_empathy(messages)
    resolution = detect_resolution(messages)
    clarity = compute_clarity(messages)
    relevance = compute_relevance(messages)
    accuracy = compute_accuracy(messages)
    completeness = compute_completeness(messages)
    avg_resp_time = compute_avg_response_time(messages)
    escalation = False
    if sentiment == "negative" and not resolution:
        escalation = True
    overall_score = compute_overall([clarity, relevance, accuracy, completeness, empathy_score])
    return {
        "clarity_score": round(clarity, 3),
        "relevance_score": round(relevance, 3),
        "accuracy_score": round(accuracy, 3),
        "completeness_score": round(completeness, 3),
        "empathy_score": round(empathy_score, 3),
        "sentiment": sentiment,
        "fallback_count": fallback_count,
        "response_time_avg_seconds": round(avg_resp_time, 2),
        "escalation_required": escalation,
        "resolution": resolution,
        "overall_score": round(overall_score, 3),
    }
