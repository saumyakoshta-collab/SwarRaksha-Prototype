from challenge_service import (
    start_challenge,
    evaluate_challenge
)


print("\nChallenge Test")
print("----------------")

challenge = start_challenge()

print("Challenge:", challenge["challenge"])
print("State:", challenge["state"])


print("\nTesting PASS:")

result = evaluate_challenge(35)

print(result)


print("\nTesting FAIL:")

result = evaluate_challenge(82)

print(result)