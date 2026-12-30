# https://docs.python.org/3/library/re.html
# retrieved 26-11-26 2am
import re

# 1. take care of ... 
# 2. take care of . (abr or sentence end)
# 3. put spaces between all other punctuation marks
abr = ["D.","Sr."]

psus = r"\.\.\."
dots = r'\b[A-Z][a-z]*\.'
# https://www.geeksforgeeks.org/python/string-punctuation-in-python/
punc = r"([(),-:;'¡¿])" # punctuation in the book WITHOUT .
punces = r"([!?])"

with open("txtoutput/zaragoza_no_trail.txt", "r") as zgz:
    book=zgz.read()
resultado = re.sub(psus, " ... ", book)
# TODO: 2.
resultado = re.sub(punc, r" \1 ", resultado)
resultado = re.sub(punces, r" \1\n", resultado)
