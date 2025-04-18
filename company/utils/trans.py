F_L = {
    "IQC_card_entries": "IQC",
    "IQC_card_entries__position": "IQC position",
    "student_entries": "Students",
    "training_class__course__training_type__updated_at": "Class-Course-Type updated at",
    "training_class__course__training_type__name": "Class-Course-Type name",
    "training_class__course__governing_body": "Class-Course governing_body",
    "training_class__course__inperson_required": "Class-Course inperson_required",
    "training_class__course__updated_at": "Class-Course updated at",
    "training_class__date": "Class date",
    "training_class__location": "Class location",
    "training_class__test_score": "Class test score",
    "training_class__updated_at": "Class updated at",
    "Identification Documents": "ID",
    "Course": "Course 222222222222",
    "employees": "Employees",
    "employees_parameters_entries": "Employees parameters",
    "employees_parameters_entries__contacts_prop__property_name": "Course ",
    "test_score": "Score",
    "updated_at": "updated at",
}


def trans(k):
    return F_L.get(k, k)
