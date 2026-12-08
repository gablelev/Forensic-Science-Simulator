from profiles import person_profile, dna_profile
from database import *

with open("loci.yaml", "r") as file:
    loci_data = yaml.safe_load(file)

# allele frequencies are accessed through allele_frequencies[locus][alleles][allele]["frequency"]

# returns the allele frequency for a given locus and allele - helper function for calculating random match probability
def get_allele_frequency(locus: str, allele: str) -> float:
    if not isinstance(locus, str) or not isinstance(allele, str):
        raise TypeError("Locus and allele must be strings.")
    if locus not in loci_data["loci"]:
        raise ValueError(f"Locus '{locus}' not found in loci data.")
    if allele not in loci_data["loci"][locus]["alleles"]:
        raise ValueError(f"Allele '{allele}' not a possible allele variant for locus '{locus}'.")
    return loci_data["loci"][locus]["alleles"][allele]["frequency"]

# function for calculating the probability of a specific genotype at a given locus and its given alleles
def calculate_locus_probability(locus: str, alleles: list) -> float:
    if not isinstance(locus, str) or not isinstance(alleles, list):
        raise TypeError("Locus must be a string and alleles must be a list of 2 alleles.")
    if len(alleles) != 2:
        raise ValueError("Alleles must be a list of exactly 2 alleles.")
    if locus not in loci_data["loci"]:
        raise ValueError(f"Locus '{locus}' not found in loci data.")
    if alleles[0] not in loci_data["loci"][locus]["alleles"] or alleles[1] not in loci_data["loci"][locus]["alleles"]:
        raise ValueError(f"One or both alleles are not possible allele variants for locus '{locus}'.")

    # formula: rmp *= 2pq for heterozygous loci (different alleles), rmp *= p^2 for homozygous loci (same alleles)
    allele1, allele2 = alleles
    p = get_allele_frequency(locus, allele1)
    q = get_allele_frequency(locus, allele2)

    return 2 * p * q if allele1 != allele2 else p ** 2

# calculate the probability of a person having a specific genotype (profile) based on allele frequencies - used to establish proof
# beyond a reasonable doubt in court cases
def random_match_probability(profile: dna_profile):
    if not isinstance(profile, dna_profile):
        raise TypeError("Profile must be a DNA profile.")

    rmp = 1

    for locus, alleles in profile.dna.items():
        # skip loci with missing data
        if alleles[0] is None or alleles[1] is None:
            continue
        # skip Amelogenin since it is not used in calculating rmp
        if locus == "Amelogenin":
            continue
        else:
            rmp *= calculate_locus_probability(locus, alleles)
    
    print(f"Random Match Probability (RMP) for the given profile: 1 in {1/rmp:.2e} ({rmp:.2e})")

# calculate the percentage similarity between two DNA profiles, best used for determing direct matches
def compare_dna_profiles(profile1: dna_profile, profile2: dna_profile) -> float:
    if not isinstance(profile1, dna_profile) or not isinstance(profile2, dna_profile):
        raise TypeError("Both profiles must be a DNA profile.")

    matching_alleles = 0
    for locus in profile1.dna.keys():
        allele1 = profile1.get_locus_data(locus)
        allele2 = profile2.get_locus_data(locus)
        #compare individual alleles at the current locus
        for a1, a2 in zip(allele1, allele2):
            if a1 is not None and a2 is not None and a1 == a2:
                matching_alleles += 1
    
    #since gender is considered when comparing DNA profiles for a direct match, there are 21 loci to compare
    percentage_similarity = (matching_alleles / 42) * 100
    return percentage_similarity

# calculate the percentage of DNA shared between two profiles, best used for determining possible family relationships
def compare_kinship(profile1: dna_profile, profile2: dna_profile) -> float:
    if not isinstance(profile1, dna_profile) or not isinstance(profile2, dna_profile):
        raise TypeError("Both profiles must be a DNA profile.")
    pass