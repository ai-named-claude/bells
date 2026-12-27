"""book.py TEXT : takes the numbered rows out of a section of the book. Rows are {number: text}."""
import re
def section(lines, a, b): return '\n'.join(lines[a-1:b])
ORD = r'(\d+)(?:st|nd|rd|th|d)'
def rows(text):
    text = re.sub(r'\[Illustration[^\]]*\]', ' ', text); text = re.sub(r'\s+', ' ', text)
    out = []; marks = list(re.finditer(rf'(?:^|(?<=[ .;]))((?:{ORD}(?:, | and |, and )?)+)(?: rows?)?(?: ?\.? ?—|, (?=pearl|plain)| (?=plain))', text))
    for i, m in enumerate(marks):
        t = text[m.end(): marks[i+1].start() if i+1 < len(marks) else len(text)].strip()
        for k in re.findall(ORD, m[1]): out.append((int(k), t))
    return out
