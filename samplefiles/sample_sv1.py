def validate_age(age: int) -> int:
    if age < 0:
        raise ValueError("Độ tuổi nhập k hợp lệ")
    if age >= 18:
        print("Ok")
    return age
result = validate_age(20)
print(result)