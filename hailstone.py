import math
def hailstone(stone: int,  loop: int, factor = 3):
    memory = []
    nodes = []
    none_nodes = []
    fibs = []

    try:
        while stone not in memory:
            memory.append(stone)
            if is_fibonacci(stone):
                print("Fib:  ", stone)
                fibs.append(stone)

            if ((2 * stone)-1)%factor == 0:
                #print(stone, " is Node with ", stone *2, " and ", ((2 * stone)-1)/factor)
                nodes.append(stone)

            else:
                #print(stone, " not node cuz ", ((2 * stone)-1)%factor)
                none_nodes.append(stone)

            if stone%2 == 0:
                stone //= 2
            else:
                stone *= factor
                stone += 1
        print(memory)
        print(len(memory))
        return nodes, none_nodes
    except:
        print(len(memory))
        
        
    


def is_fibonacci(n: int) -> bool:
    if n < 0:
        return False

    x1 = 5 * n * n + 4
    x2 = 5 * n * n - 4

    return is_perfect_square(x1) or is_perfect_square(x2)

def is_perfect_square(x: int) -> bool:
    s = int(math.isqrt(x))
    return s * s == x

    
f = -20
row1 = hailstone(f, -1)
row1 = hailstone(f-1, -1)
row1 = hailstone(f-2, -1)
#print(is_fibonacci(8))  # True
# False


"""
objects = []
for i in range(1, 30000):
    print(((2 * i)-1)%3)
    if ((2 * i)-1)%3 == 2 and i%11 == 0:
        objects.append(i)

print(objects)"""