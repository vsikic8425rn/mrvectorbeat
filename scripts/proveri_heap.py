import heapq

red = []

heapq.heappush(red, (-3, "car"))
heapq.heappush(red, (-5, "cat"))
heapq.heappush(red, (-2, "cart"))

while red:
    negativna_ucestalost, ime = heapq.heappop(red)
    ucestalost = -negativna_ucestalost

    print(ime, ucestalost)
