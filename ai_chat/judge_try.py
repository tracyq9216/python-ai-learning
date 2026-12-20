from kit_judge import find_hard_words

easy = ["apple", "banana", "orange", "grape"]
hard = ["orange", "lemon", "citron", "bergamot", "calamondin"]

print("easy:", find_hard_words(easy, "4-5"))
print("hard:", find_hard_words(hard, "8-10"))