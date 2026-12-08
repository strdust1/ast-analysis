import os       # import

n = 3           # Assign x 2    
ok = True

while n > 0 and ok:     ## có while, có BoolOp 
    n -= 1              # Assign 
    ok = os.path.exists(".")            # Attribute x 2