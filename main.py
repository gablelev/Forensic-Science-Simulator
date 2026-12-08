from profiles import person_profile, dna_profile
from generators import *
from database import *
from compare import *
from faker import Faker

profile = random_dna_profile()
profile.print_full_profile()

similarity = compare_dna_profiles(profile, profile)
print(similarity)
# freq = get_allele_frequency("D3S1358", "15")
# print(freq)
rpm = random_match_probability(profile)

# suspect = person_profile()
# victim = person_profile()
# victim.set_dna_profile(random_dna_profile())
# suspect.set_dna_profile(random_dna_profile())
# upload(suspect)
# #suspect.print_full_profile()
# upload(victim)

# evidence = evidence()
# evidence.set_dna_profile(suspect.dna_profile)
# upload(evidence)

# case_profile = case_profile()
# case_profile.add_suspect(suspect)
# case_profile.add_victim(victim)
# case_profile.add_evidence(evidence)
# evidence.print_full_profile()
# upload(case_profile)

# case_profile.print_full_case_profile()
