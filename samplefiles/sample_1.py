import math         # có import
total: int = 0      # Annassign 
count = 3           # Assign
for i in range(count): ## có for
    if i > 0 and math.isfinite(i):      # Có BoolOp ở and và Attribute ở math.isfinite
        total += i
print(math.pi)                          # Có Attrinbute ở math.pi
