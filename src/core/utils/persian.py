import itertools as it

REPLACE_LIST = [('ي', 'ی'), ('ك', 'ک')]


def replace_terms(letter):
    """
    if the letter is found in the REPLACE_LIST, return a tuple witch contains that letter and the other language
    alternative, else return the letter itself.
    """
    for persian_term, arabic_term in REPLACE_LIST:
        replace_letter = None

        if letter == persian_term:
            replace_letter = arabic_term

        elif letter == arabic_term:
            replace_letter = persian_term

        if replace_letter is not None:
            return letter, replace_letter

    return letter


def normalize_str(str_input):
    for item in REPLACE_LIST:
        str_input = str_input.replace(item[0], item[1])
    return str_input


def replace_half_space_with(target_char, symbol):
    return symbol.replace('\u200c', target_char).replace('\u200f', target_char)


def str_permutations(word):
    """
     lu_sequence returns a list witch contains arabic and persian letter for every letter in the given word say we want
     all possibilities with security name ‍‍‍`شاراک`:
        ['ش' ,('آ', 'ا'), 'ر' ,('آ', 'ا') ,('ك', 'ک')]

    `it.product` is a python standard function witch creates product of given iterables in above example, first two are:
        ['ش' ,'آ', 'ر' ,'آ' ,'ك']
        ['ش' ,'ا', 'ر' ,'آ' ,'ك']

     then ''.join gives us the word to look for later in database query
    """
    lu_sequence = (replace_terms(letter) for letter in word)
    return [''.join(x) for x in it.product(*lu_sequence)]


def get_full_terms(terms):
    result_terms = []
    for term in terms:
        result_terms.extend(str_permutations(term))
    return result_terms
