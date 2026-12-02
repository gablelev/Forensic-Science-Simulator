import os
import yaml
from profiles import person_profile, dna_profile, case_profile, evidence, is_valid_uuid

def load_database() -> dict:
    #see if the database file already exists - if not, create database
    if not os.path.exists("database.yaml"):
        file = os.open("database.yaml", os.O_CREAT)
        os.write(file, b"profiles: {}\ncases: {}\nevidence: {}\n")
        os.close(file)
    
    #load database
    with open("database.yaml", "r") as f:
        database = yaml.safe_load(f)
    
    return database

#return a person_profile from the database from their uuid
#function built with intention to be used in the future for a GUI to search for profiles by uuid
def get_profile_from_database_uuid(uuid: str, database: dict = None) -> 'person_profile':
    if not isinstance(uuid, str):
        raise TypeError("UUID must be a string")

    if not is_valid_uuid(uuid):
        raise ValueError("Invalid UUID")

    if database is None:
        database = load_database()
        
    if uuid in database["profiles"]:
        person_data = database["profiles"][uuid]
        dna = dna_profile(person_data["dna_profile"])
        parents = person_data.get("parents", [])
        siblings = person_data.get("siblings", [])
        children = person_data.get("children", [])
        #a person_profile includes a dna profile and its metadata
        #construct the dna profile with its metadata to be stored in the person_profile
        dna_profile_data = dna_profile(
            dna=person_data["dna_profile"],
            dna_profile_id=person_data["dna_profile_id"],
            dna_source=person_data["dna_source"],
            blood_type=person_data["dna_blood_type"]
        )
        return person_profile(
            uid=uuid,
            dna=dna_profile_data,
            name=person_data["name"],
            age=person_data["age"],
            sex=person_data["sex"],
            mother=person_data.get("mother"),
            father=person_data.get("father"),
            siblings=siblings,
            children=children
        )

#return a list of person_profiles from the database that match/include a given name
#function built with intention to be used in the future for a GUI to search for profiles by name
def get_profile_from_database_name(name: str, database: dict = None) -> list['person_profile']:
    if not isinstance(name, str):
        raise TypeError("Name must be a string")

    profiles = []
    if database is None:
        database = load_database()

    for uuid, person_data in database["profiles"].items():
        if person_data["name"].lower() == name.lower() or person_data["name"].lower() == name.lower().replace(" ", ""):
            dna = dna_profile(person_data["dna_profile"])
            parents = person_data.get("parents", [])
            siblings = person_data.get("siblings", [])
            children = person_data.get("children", [])
            #each person profile includes dna profile metadata
            dna_profile_data = dna_profile(
                dna=person_data["dna_profile"],
                dna_profile_id=person_data["dna_profile_id"],
                dna_source=person_data["dna_source"],
                blood_type=person_data["dna_blood_type"]
            )
            profiles.append(person_profile(
                uid=uuid,
                dna=dna_profile_data,
                name=person_data["name"],
                age=person_data["age"],
                sex=person_data["sex"],
                mother=person_data.get("mother"),
                father=person_data.get("father"),
                siblings=siblings,
                children=children
            ))
    return profiles

#returns an evidence object from the database given its ID
def get_evidence_from_database(evidence_id: str, database: dict = None) -> 'evidence':
    if not isinstance(evidence_id, str):
        raise TypeError("Evidence ID must be a string")
    
    if not is_valid_uuid(evidence_id):
        raise ValueError("Invalid Evidence ID")

    if database is None:
        database = load_database()

    if evidence_id in database["evidence"]:
        evidence_data = database["evidence"][evidence_id]
        dna = dna_profile(evidence_data["dna_profile"])
        return evidence(
            dna = dna,
            source = evidence_data["source"],
            person_source = evidence_data["person_source"],
            date_collected = evidence_data["date_collected"],
            related_case_id = evidence_data["related_case_id"]
        )

#returns a list of all person_profiles (suspects and victims) from a given case id
def get_profile_list_from_case(case_id: str, database: dict = None) -> list['person_profile']:
    if not isinstance(case_id, str):
        raise TypeError("Case ID must be a string")
    
    if not is_valid_uuid(case_id):
        raise ValueError("Invalid Case ID")

    if database is None:
        database = load_database()

    profile_list = []
    if case_id in database["cases"]:
        case_data = database["cases"][case_id]
        for profile_id in case_data["case_suspect_list"] + case_data["case_victim_list"]:
            if profile_id in database["profiles"]:
                person_data = database["profiles"][profile_id]
                dna = dna_profile(person_data["dna_profile"])
                parents = person_data.get("parents", [])
                siblings = person_data.get("siblings", [])
                children = person_data.get("children", [])
                profile_list.append(person_profile(
                    uid=profile_id,
                    dna_profile=dna,
                    name=person_data["name"],
                    age=person_data["age"],
                    sex=person_data["sex"],
                    mother=person_data.get("mother"),
                    father=person_data.get("father"),
                    siblings=siblings,
                    children=children
                ))
    return profile_list

#returns a list of evidence as evidence objects from a given case id
def get_evidence_list_from_case(case_id: str, database: dict = None) -> list['evidence']:
    if not isinstance(case_id, str):
        raise TypeError("Case ID must be a string")
    
    if not is_valid_uuid(case_id):
        raise ValueError("Invalid Case ID, check that the case ID is a valid UUID format.")

    if database is None:
        database = load_database()

    evidence_list = []
    if case_id in database["cases"]:
        case_data = database["cases"][case_id]
        for evidence_id in case_data["case_evidence_list"]:
            if evidence_id in database["evidence"]:
                evidence_data = database["evidence"][evidence_id]
                dna = dna_profile(evidence_data["dna_profile"])
                evidence_list.append(evidence(
                    dna = dna,
                    dna_profile_id = dna.dna_profile_id,
                    source = evidence_data["source"],
                    person_source = evidence_data["person_source"],
                    date_collected = evidence_data["date_collected"],
                    related_case_id = evidence_data["related_case_id"]
                ))
    return evidence_list

#returns a list of suspects person profiles from a case id
def get_suspect_list_from_case(case_id: str, database: dict = None) -> list['person_profile']:
    if not isinstance(case_id, str):
        raise TypeError("Case ID must be a string")
    
    if not is_valid_uuid(case_id):
        raise ValueError("Invalid Case ID, check that the case ID is a valid UUID format.")

    if database is None:
        database = load_database()

    suspect_list = []
    if case_id in database["cases"]:
        case_data = database["cases"][case_id]
        for suspect_id in case_data["case_suspect_list"]:
            if suspect_id in database["profiles"]:
                suspect_data = database["profiles"][suspect_id]
                suspect_list.append(person_profile(
                    uid = suspect_id,
                    name = suspect_data["name"],
                    age = suspect_data["age"],
                    sex = suspect_data["sex"],
                    mother = suspect_data.get("mother"),
                    father = suspect_data.get("father"),
                    siblings = suspect_data.get("siblings"),
                    children = suspect_data.get("children"),
                    dna = dna_profile(suspect_data["dna_profile"])
                ))
    return suspect_list

#returns a list of victims person profiles from a case id
def get_victim_list_from_case(case_id: str, database: dict = None) -> list['person_profile']:
    if not isinstance(case_id, str):
        raise TypeError("Case ID must be a string")
    
    if not is_valid_uuid(case_id):
        raise ValueError("Invalid Case ID, check that the case ID is a valid UUID format.")

    if database is None:
        database = load_database()

    victim_list = []
    if case_id in database["cases"]:
        case_data = database["cases"][case_id]
        for victim_id in case_data["case_victim_list"]:
            if victim_id in database["profiles"]:
                victim_data = database["profiles"][victim_id]
                victim_list.append(person_profile(uid = victim_id,
                    name = victim_data["name"],
                    age = victim_data["age"],
                    sex = victim_data["sex"],
                    mother = victim_data.get("mother"),
                    father = victim_data.get("father"),
                    siblings = victim_data.get("siblings"),
                    children = victim_data.get("children"),
                    dna = dna_profile(victim_data["dna_profile"])
                ))
    return victim_list

#returns general case information given a case ID
def get_case_info_from_database(case_id: str, database: dict = None) -> 'case_profile':
    if not isinstance(case_id, str):
        raise TypeError("Case ID must be a string")
    
    if not is_valid_uuid(case_id):
        raise ValueError("Invalid Case ID, check that the case ID is a valid UUID format.")

    if database is None:
        database = load_database()

    if case_id in database["cases"]:
        case_data = database["cases"][case_id]
        return case_profile(
            case_id = case_id,
            case_location = case_data["case_location"],
            evidence_list = get_evidence_list_from_case(case_id),
            suspect_list = case_data["case_suspect_list"],
            victim_list = case_data["case_victim_list"]
        )
    else:
        raise ValueError(f"Case ID '{case_id}' not found in database.")

#uploads data to database - can accept person profiles, case profiles, or evidence as argument
def upload(profile: person_profile or case_profile or evidence):
    if not isinstance(profile, (person_profile, case_profile, evidence)):
        raise TypeError("Profile must be an instance of person_profile, case_profile, or evidence.")
    if os.path.exists("database.yaml"):
        with open("database.yaml", "r") as file:
            existing_data = yaml.safe_load(file) or {}
    else:
        existing_data = {}

    #instantiate profiles, cases, and evidence if not present in existing data
    if "profiles" not in existing_data:
        existing_data['profiles'] = {}
    if "cases" not in existing_data:
        existing_data['cases'] = {}
    if "evidence" not in existing_data:
        existing_data['evidence'] = {}
    
    #format data for cases section of database
    if isinstance(profile, case_profile):
        data = {
            "case_location": profile.case_location,
            "case_evidence_list": profile.evidence_list,
            "case_suspect_list": profile.suspect_list,
            "case_victim_list": profile.victim_list
        }

        existing_data['cases'][profile.case_id] = data

    #format data for evidence section of database
    #an evidence contains a DNA profile, which is represented by its DNA profile id
    elif isinstance(profile, evidence):
        data = {
            "dna_profile_id": profile.dna_profile_id,
            "dna_profile": profile.dna_profile.dna,
            "dna_source": profile.source,
            "person_source": profile.person_source,
            "date_collected": profile.date_collected,
            "related_case_id": profile.related_case_id
        }

        existing_data['evidence'][profile.evidence_id] = data

    #format data for person profile section of database
    #a person profile contains personal information and DNA profile information
    elif isinstance(profile, person_profile):
        data = {
            "dna_profile_id": profile.dna_profile.dna_profile_id,
            "dna_profile": profile.dna_profile.dna,
            "dna_source": profile.dna_profile.dna_source,
            "dna_blood_type": profile.dna_profile.blood_type,
            "name": profile.name,
            "age": profile.age,
            "sex": profile.sex,
            "mother": profile.mother,
            "father": profile.father,
            "siblings": profile.siblings,
            "children": profile.children
        }

        existing_data['profiles'][profile.uid] = data

    #finalize writing data to database
    try:
        with open("database.yaml", "w") as file:
            yaml.safe_dump(existing_data, file, sort_keys=False)
            print(f"Successfully uploaded {type(profile).__name__} to database.yaml.")
    except Exception as e:
        print(f"Error writing to database.yaml: {e}")