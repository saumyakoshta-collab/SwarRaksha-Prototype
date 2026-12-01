from risk_fusion import RiskFusion


fusion = RiskFusion()


result = fusion.calculate(
    voice_authenticity_score=70.06,
    conversation_risk_score=90.0
)


print("\nRisk Fusion Result")
print("------------------")

for key, value in result.items():
    print(f"{key}: {value}")