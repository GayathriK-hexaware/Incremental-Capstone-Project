from entity.fraud_flag import FraudFlag

flag = FraudFlag(901, 501, "Multiple rapid transfers", "2026-12-04", False)

flag.mark_reviewed()
print("Reviewed:", flag.reviewed)

try:
    flag.mark_reviewed()
except ValueError as e:
    print("Review Error:", e)

try:
    flag.reviewed = False
except ValueError as e:
    print("Reset Error:", e)