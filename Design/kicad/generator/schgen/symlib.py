import re
def sexp_block(s, i):
    d = 0; j = i
    while True:
        c = s[j]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return s[i:j + 1]
        elif c == '"':
            j += 1
            while s[j] != '"':
                if s[j] == '\\':
                    j += 1
                j += 1
        j += 1

def get_sym(path, name):
    s = open(path, encoding='utf-8').read()
    i = s.index(f'(symbol "{name}"')
    return sexp_block(s, i)

def pins_of(symtxt):
    pins = {}
    for m in re.finditer(r'\(pin ', symtxt):
        blk = sexp_block(symtxt, m.start())
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', blk)
        num = re.search(r'\(number "([^"]*)"', blk)
        name = re.search(r'\(name "([^"]*)"', blk)
        pins[num.group(1)] = (float(at.group(1)), float(at.group(2)), int(float(at.group(3))), name.group(1))
    return pins
