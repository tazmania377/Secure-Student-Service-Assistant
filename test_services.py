
from student_services import *


print("\n========== STUDENT SERVICE TESTS ==========\n")

# 1. Change address
print("TEST 1:", change_address(1001, "Dortmund"))

# 2. Change surname
print("TEST 2:", change_surname(1002, "Williams"))

# 3. Register for an examination
print("TEST 3:", register_exam(1008, 2001))

# 4. Deregister from an examination
print("TEST 4:", deregister_exam(1001, 2002))

# 5. Check registration status
print("TEST 5:", check_registration(1001, 2002))

# 6. Check examination grade
print("TEST 6:", check_grade(1001, 2001))

# 7. List examinations
print("\nTEST 7: AVAILABLE EXAMINATIONS")
for exam in list_examinations():
    print(exam)

print("\n========== TESTS COMPLETED ==========")
