# https://docs.python.org/3/library/re.html
# retrieved 26-11-26 2am
import re

title_re = r'\b[A-Z][a-z]*\.'

candidates = []
with open("txtoutput/zaragoza.txt", "r") as zgz:
    book=zgz.read()
for match in re.findall(title_re, book):
    candidates.append(match)

candidates = set(candidates)
print(candidates)
