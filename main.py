from profiles import person_profile, dna_profile
from generators import *
from database import *
from faker import Faker

suspect = person_profile()
dna = random_dna_profile()
suspect.set_dna_profile(dna)
suspect.print_full_profile()
upload(suspect)

retrieved_suspect = get_profile_from_database_uuid(suspect.uid)
retrieved_suspect.print_full_profile()