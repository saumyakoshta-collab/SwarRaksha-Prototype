from conversation_analyzer import ConversationAnalyzer


analyzer = ConversationAnalyzer()


# Test transcript
transcript = """
Your bank account will be blocked immediately.
You need to give me the OTP and transfer the money right now.
"""


result = analyzer.analyze(
    text=transcript,
    duration_seconds=8
)


print("\nConversation Analysis")
print("---------------------")

print(
    f"Conversation Risk Score: "
    f"{result['risk_score']}/100"
)

print(
    f"Risk Level: "
    f"{result['risk_level']}"
)

print(
    f"Matched Indicators: "
    f"{result['matched_indicators']}"
)

print(
    f"Speech Rate: "
    f"{result['speech_rate_wpm']} WPM"
)