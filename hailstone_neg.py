import math




def pickNextStone(last_stone):

    isOdd = True if last_stone%2 == 1 else False
    isDerived = True if (last_stone-1)%3 == 0 else False


    if last_stone in (-1, -5, -17):
        return pickNextStone( (3 * last_stone) + 1)

    else:
        Child = last_stone/2 if not isOdd else (3 * last_stone)+1
        ParentD2 = 2 * last_stone
        ParentD3 = int((last_stone-1)/3) if isDerived else None
        Sibling = Child * 2 if isOdd else int((Child-1)/3)

    

    return Child, ParentD2, ParentD3, Sibling, last_stone
        




#Child, ParentD2, ParentD3, Sibling, tested_stone = pickNextStone(last_stone)
#print("Child ", Child, "   Parent/2 ", ParentD2, "    Parent3 ", ParentD3, "   Sibling ", Sibling, " for ", tested_stone)
def hailstone_neg_sequence(Child):
    tested_stone = last_stone = Child
    count = 0
    while last_stone == tested_stone:
        last_stone = Child
        Child, ParentD2, ParentD3, Sibling, tested_stone = pickNextStone(last_stone)
        print("Child ", Child, "   Parent/2 ", ParentD2, "    Parent3 ", ParentD3, "   Sibling ", Sibling, " for ", tested_stone, " given ", last_stone)
        count += 1
    
    return count, int(last_stone)

def next_hailstone(level_incriment):
    root = -17
    last_stone = None
    while root != last_stone:
        steps, last_stone = hailstone_neg_sequence(level_incriment)
        level_incriment += +1
    return level_incriment-1

print(next_hailstone(-22))
"""
rail_track = {}

for i in range(-1, -3, -1):
    steps, forest_root = hailstone_neg_sequence(i)
    rail_track[i] = {"steps": steps, "forest_root": forest_root}

print(rail_track)
"""



"""
seen = {}
duplicates = []

for stone, data in rail_track.items():
    key = (data["steps"], data["forest_root"])
    if key in seen:
        duplicates.append((seen[key], stone))
    else:
        seen[key] = stone

print("Duplicates: ", duplicates)
"""

