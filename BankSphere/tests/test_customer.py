from entity.customer import Customer

customer = Customer(101, "Gayathri", "K", "gayathri@gmail.com", "IND101")

print(customer.customer_id)
print(customer.first_name)
print(customer.last_name)
print(customer.email)
print(customer.national_id)

customer.first_name = "Priya"
print(customer.first_name)


print(customer.accounts)