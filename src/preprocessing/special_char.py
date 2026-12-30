# https://www.geeksforgeeks.org/python/string-punctuation-in-python/
import string

candidates = []
with open("txtoutput/zaragoza.txt", "r") as zgz:
    book=zgz.read()
for char in book:
    if char in string.punctuation:
        candidates.append(char)

candidates = set(candidates)
print(candidates)
