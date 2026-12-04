from entity.fraud_flag import FraudFlag

flag = FraudFlag(901, 501, "Multiple rapid transfers", "2026-12-04", False)

print("Flag ID:", flag.flag_id)
print("Transaction ID:", flag.transaction_id)
print("Reason:", flag.reason)
print("Flagged On:", flag.flagged_on)
print("Reviewed:", flag.reviewed)

flag.mark_reviewed()
print("After Review:", flag.reviewed)

try:
    flag.mark_reviewed()
except ValueError as e:
    print("Error:", e)