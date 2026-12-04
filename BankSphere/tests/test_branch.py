from entity.branch import Branch

branch = Branch(801, "Chennai Main Branch", "Chennai")

print("Branch ID:", branch.branch_id)
print("Branch Name:", branch.branch_name)
print("City:", branch.city)

branch.city = "Coimbatore"
print("Updated City:", branch.city)