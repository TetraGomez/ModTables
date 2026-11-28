#test
import pixie
import sympy

# Canonical operations
def addition(a, b):
    return a + b

def multiplication(a, b):
    return a * b

def exponentiation(a, b):
    return a ** b

def distance(a, b):
    return abs(a - b)

def maximum(a, b):
    return max(a, b)

def minimum(a, b):
    return min(a, b)

# Bitwise operations
def bitwise_xor(a, b):
    return a ^ b

# String operations
def concatenation(a, b):
    return int(str(a) + str(b))

def multiplicative_concatenation(a, b):
    if a == 0 or b == 0:
        return 0
    else:
        rep = a
        for i in range(b - 1):
            rep = concatenation(a, rep)
        return rep

def concatenation_forced_commutative_xor_cross_minimum(a, b):
    return force_commutative(a, b, concatenation, bitwise_xor, minimum)

def concatenation_forced_commutative_minimum_cross_maximum(a, b):
    return force_commutative(a, b, concatenation, minimum, maximum)

def multiplicative_concatenation_forced_commutative_xor_cross_minimum(a, b):
    return force_commutative(a, b, multiplicative_concatenation, bitwise_xor, minimum)

# multiplication of concatenation!!!
def interleave(a, b):
    a_str = str(a)
    b_str = str(b)
    pad = abs(len(a_str) - len(b_str))
    if len(a_str) < len(b_str):
        for i in range(pad):
            a_str += "*"
    if len(b_str) < len(a_str):
        for i in range(pad):
            b_str += "*"
    interleave = ""
    for i in range(len(a_str)):
        if a_str[i] != "*":
            interleave += a_str[i]
        if b_str[i] != "*":
            interleave += b_str[i]
    return int(interleave)

def multiplicative_interleave(a, b):
    if a == 0 or b == 0:
        return 0
    else:
        rep = a
        for i in range(b - 1):
            rep = interleave(a, rep)
        return rep

def interleave_forced_commutative_add_cross_multiply(a, b):
    return force_commutative(a, b, interleave, addition, multiplication)

def interleave_forced_commutative_xor_cross_multiply(a, b):
    return force_commutative(a, b, interleave, bitwise_xor, multiplication)

def pad(a, b):
    return int(str(b) + str(a) + str(b))

# Quirky operations
def digital_sum(a, b):
    return sum(int(x) for x in str(a)) + sum(int(x) for x in str(b))

def pair_digital_sum(a, b):
    return pair_off(a, concatenation, "0", side="pre") + pair_off(b, concatenation, "0", side="pre")

def multiplicative_pair_off(a, b):
    return pair_off(a, multiplication, "1") + pair_off(b, multiplication, "1")

def exponential_pair_off(a, b):
    return pair_off(a, exponentiation, "1") + pair_off(b, exponentiation, "1")

def force_commutative(a, b, combine, commutative_a, commutative_b):
    return combine(commutative_a(a, b), commutative_b(a, b))

# Unary operations
def pair_off(num, combine, pad, side="post"):
    num_str = str(num)
    # If the string is of odd length, pad is used so that we have one of
    # combine(<last digit>, pad) = <last digit>
    # combine(<first digit>, pad) = <first digit>
    if len(num_str) % 2 == 1:
        if side == "post":
            num_str += pad
        if side == "pre":
            num_str = pad + num_str
    return sum([combine(int(pair[0]), int(pair[1])) for pair in
                [num_str[2 * i] + num_str[2 * i + 1]
                 for i in range(len(num_str) // 2)]])

##########################################################################################
# GROUP ALGORITHMS

def is_associative(n, op):
    associative = True
    c1, c2, c3 = None, None, None
    elements = [x for x in range(n)]
    for e1 in elements:
        for e2 in elements:
            for e3 in elements:
                if op(op(e1, e2), e3) != op(e1, op(e2, e3)):
                    associative = False
                    c1, c2, c3 = e1, e2, e3
                    break
    return associative, c1, c2, c3

def has_inverses(n, op):
    elements = [x for x in range(n)]
    inverses = []
    for element in elements:
        found_inverse = False
        for candidate_inverse in elements:
            if not found_inverse:
                if op(element, candidate_inverse) % n == 1:
                    if op(candidate_inverse, element) % n == 1:
                        inverses.append(candidate_inverse)
                        found_inverse = True
        if not found_inverse:
            inverses.append(None)
    while len(elements) > 0 and None in inverses:
        # get the index of the first None in inverses
        i = inverses.index(None)
        # remove the element with that index from elements and inverses
        del inverses[i]
        element = elements.pop(i)
        # replace all copies of the removed element in the inverses list with None
        if element in inverses:
            i = inverses.index(element)
            inverses[i] = None    
    if len(elements) == 0:
        verdict = False
    else:
        verdict = True
    return verdict, elements, inverses

##########################################################################################

def make_image(n, side_len, color_scheme, combine, color_tint):
    print("Creating Image", end="")
    table = [[combine(col, row) % n for col in range(n)] for row in range(n)]
    print(".", end="")
    image = pixie.Image(side_len * n, side_len * n)
    paint = pixie.Paint(pixie.SOLID_PAINT)
    ctx = image.new_context()
    for row in range(n):
        for col in range(n):
            color_scheme(table[row][col], n, a, b, combine, ctx, paint, color_tint)
            ctx.fill_rect(col * side_len, row * side_len, side_len, side_len)
    print(".", end="")
    filename = create_filename(n, side_len, combine, color_tint)
    image.write_file(filename + ".png")
    print(".")
    print("Wrote image to: {0}".format(filename))

def create_filename(n, side_len, combine, color_tint):
    primeness = "prime" if sympy.isprime(n) else "composite"
    filename = "{0}{1}{2}_table_mod_{3}_{4}_x{5}"
    filename = filename.format(home_dir, sub_dir, combine.__name__, n, primeness, side_len)
    if color_scheme == grayscale and do_highlighting:
        filename += "_{0}a{1}b".format(a, b)
    if color_scheme == tinted:
        filename += "_" + color_tint
    return filename

def grayscale(num, n, a, b, combine, ctx, paint, color_tint):
    if do_highlighting and num == a:
        paint.color = pixie.Color(1, 0, 0, 1)
    elif do_highlighting and do_b and num == b:
        paint.color = pixie.Color(0, 1, 0, 1)
    elif do_highlighting and do_combine and num == combine(a, b) % n:
        paint.color = pixie.Color(0, 0, 1, 1)
    else:
        p_color = float(num) / float(n - 1)
        paint.color = pixie.Color(p_color, p_color, p_color, 1)
        ctx.fill_style = paint

def tinted(num, n, a, b, combine, ctx, paint, color_tint):
    p_color = float(num) / float(n - 1)
    if color_tint == "red":
        paint.color = pixie.Color(1, p_color, p_color, 1)
    elif color_tint == "green":
        paint.color = pixie.Color(p_color, 1, p_color, 1)
    elif color_tint == "blue":
        paint.color = pixie.Color(p_color, p_color, 1, 1)
    elif color_tint == "yellow":
        paint.color = pixie.Color(1, 1, p_color, 1)
    elif color_tint == "purple":
        paint.color = pixie.Color(1, p_color, 1, 1)
    elif color_tint == "teal":
        paint.color = pixie.Color(p_color, 1, 1, 1)
    else:
        raise ValueError(
            "Color not recognized. Try red, green, blue, yellow, purple, or teal.")
    ctx.fill_style = paint
    

##########################################################################################
# PARAMETERS
#n = 333
#side_len = 2
#color_scheme = tinted
#color_tint = "red"
#operation = multiplicative_interleave

# Color scheme must be grayscale to do highlighting
#do_highlighting = True
#do_b = False
#do_combine = False
#a = n - 500
#b = 0

#do_multiple = True
#start_range = 2
#end_range = 101

#sub_dir = "Multiplicative Interleave/"
#home_dir = "C:/Users/delic/Pictures/Math/Mod Tables/"
#
##########################################################################################

#def run():
#    if do_multiple:
#        for i in range(start_range, end_range):
#            make_image(i, side_len, color_scheme, operation, color_tint)
#    else:
#        make_image(n, side_len, color_scheme, operation, color_tint)

#print(is_associative(n, concatenation))

#print('Hello World')

#run()

#for n in range(start_range, end_range):
#    print(n)
#    print(is_finite_group(n, operation))
#    print()

#print(concatenation(concatenation(1, 0), 0) != concatenation(1, concatenation(0, 0)))

#print(concatenation(concatenation(1, 0), 0))
#print(concatenation(1, concatenation(0, 0)))
