from mrvectorbeat.operacije import presek, unija, razlika

prva = [1, 3, 5, 8]
druga = [2, 3, 8, 10]

print("Presek:", presek(prva, druga))
print("Unija:", unija(prva, druga))
print("Prva - druga:", razlika(prva, druga))
print("Druga - prva:", razlika(druga, prva))