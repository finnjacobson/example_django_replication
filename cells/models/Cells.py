from django.db import models

# Enum for Employee Type
class EmployeeType(models.TextChoices):
    NORMAL = 'Normal', 'Normal'
    INSTRUCTOR = 'Instructor', 'Instructor'
    SQUAD_BOSS = 'SquadBoss', 'Squad Boss'
    CREW_BOSS = 'CrewBoss', 'Crew Boss'

class Employee(models.Model):
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    file = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    job_title = models.CharField(max_length=255, blank=True, null=True)
    crew_2024 = models.CharField(max_length=255, blank=True, null=True)
    rating = models.CharField(max_length=255, blank=True, null=True)
    ranking_1_to_10 = models.CharField(max_length=255, blank=True, null=True)
    manifest_id = models.DateField(blank=True, null=True)
    medical_card_expiration_date = models.DateField(blank=True, null=True)
    mspa_expiration_date = models.DateField(blank=True, null=True)
    mspa_number = models.CharField(max_length=255, blank=True, null=True)
    mspa_signature_pages = models.CharField(max_length=255, blank=True, null=True)
    pay_check_employee_id = models.CharField(max_length=255, blank=True, null=True)
    records_crwb_t_fire_days = models.IntegerField(blank=True, null=True)
    records_crwb_t_hotline_fires = models.IntegerField(blank=True, null=True)
    records_f1_fire_days = models.IntegerField(blank=True, null=True)
    records_f1_hotline_fires = models.IntegerField(blank=True, null=True)
    records_f1_t_fire_days = models.IntegerField(blank=True, null=True)
    records_f1_t_hotline_fires = models.IntegerField(blank=True, null=True)
    records_f2_fire_days = models.IntegerField(blank=True, null=True)
    records_f2_hotline_fires = models.IntegerField(blank=True, null=True)
    records_sent = models.DateField(blank=True, null=True)
    refresher = models.IntegerField(blank=True, null=True)
    rt_130_webinar = models.IntegerField(blank=True, null=True)
    s130 = models.IntegerField(blank=True, null=True)
    s130_online_component = models.IntegerField(blank=True, null=True)
    s_130_test_score = models.IntegerField(blank=True, null=True)
    s_130_l_180_webinar = models.IntegerField(blank=True, null=True)
    s131 = models.IntegerField(blank=True, null=True)
    s190 = models.DateField(blank=True, null=True)
    s_190_test_score = models.CharField(max_length=255, blank=True, null=True)
    s_190_webinar = models.DateField(blank=True, null=True)
    s_212 = models.DateField(blank=True, null=True)
    s_230_290 = models.DateField(blank=True, null=True)
    sawyer = models.BooleanField(default=False)
    wotc2020 = models.CharField(max_length=255, blank=True, null=True)
    wftg_profile = models.CharField(max_length=255, blank=True, null=True)
    weight_lbs = models.IntegerField(blank=True, null=True)
    waist = models.IntegerField(blank=True, null=True)
    unavailable_date = models.DateField(blank=True, null=True)
    unemployment_insurance = models.DateField(blank=True, null=True)
    sub_job_title = models.CharField(max_length=255, blank=True, null=True)
    social_security_number = models.IntegerField(blank=True, null=True)
    size_shirt = models.IntegerField(blank=True, null=True)
    size_pants = models.CharField(max_length=255, blank=True, null=True)
    size_jacket = models.IntegerField(blank=True, null=True)
    shirt_size = models.IntegerField(blank=True, null=True)
    scheduled_training = models.CharField(max_length=255, blank=True, null=True)
    sawyer_rating_safety_ability = models.CharField(max_length=255, blank=True, null=True)
    refresher_date = models.DateField(blank=True, null=True)
    ready = models.DateField(blank=True, null=True)
    rcc_student_id = models.CharField(max_length=255, blank=True, null=True)
    pre_season_crew = models.CharField(max_length=255, blank=True, null=True)
    practice_dispatch_crew = models.CharField(max_length=255, blank=True, null=True)
    place_of_birth = models.CharField(max_length=255, blank=True, null=True)
    peak_performance_effort_score = models.CharField(max_length=255, blank=True, null=True)
    payroll_id = models.CharField(max_length=255, blank=True, null=True)
    passport_number = models.CharField(max_length=255, blank=True, null=True)
    passport_expiration_date = models.DateField(blank=True, null=True)
    packtest_results = models.CharField(max_length=255, blank=True, null=True)
    pack_test_date = models.DateField(blank=True, null=True)
    need_for_work_ranking = models.CharField(max_length=255, blank=True, null=True)
    mspa_status = models.CharField(max_length=255, blank=True, null=True)
    mspa_application_status = models.CharField(max_length=255, blank=True, null=True)
    manifest_date = models.DateField(blank=True, null=True)
    male_for_company_manifest = models.BooleanField(default=False)
    m_410 = models.DateField(blank=True, null=True)
    lsa_date = models.DateField(blank=True, null=True)
    last_fire = models.DateField(blank=True, null=True)
    last_communication_with_db = models.DateField(blank=True, null=True)
    last_attempted_communication = models.DateField(blank=True, null=True)
    l_180_webinar = models.DateField(blank=True, null=True)
    l180 = models.DateField(blank=True, null=True)
    is_200_b = models.DateField(blank=True, null=True)
    iqc_provider = models.CharField(max_length=255, blank=True, null=True)
    iqc_issue_date = models.DateField(blank=True, null=True)
    interested = models.DateField(blank=True, null=True)
    identification_type = models.CharField(max_length=255, blank=True, null=True)
    ics100 = models.DateField(blank=True, null=True)
    ics_certification_date = models.DateField(blank=True, null=True)
    ica_number = models.DateField(blank=True, null=True)
    i9 = models.DateField(blank=True, null=True)
    i700 = models.DateField(blank=True, null=True)
    hr_audit = models.DateField(blank=True, null=True)
    high_school_gpa = models.CharField(max_length=255, blank=True, null=True)
    high_school_attended = models.CharField(max_length=255, blank=True, null=True)
    height_inches = models.CharField(max_length=255, blank=True, null=True)
    hair_color = models.CharField(max_length=255, blank=True, null=True)
    first_aid_cpr = models.DateField(blank=True, null=True)
    first_aid_skills_session = models.DateField(blank=True, null=True)
    first_aid_online = models.DateField(blank=True, null=True)
    first_aid_instructor = models.DateField(blank=True, null=True)
    fingerprint_expiration = models.DateField(blank=True, null=True)
    field_training = models.DateField(blank=True, null=True)
    female_for_company_manifest = models.BooleanField(default=False)
    eye_color = models.CharField(max_length=255, blank=True, null=True)
    experience_and_lsa = models.CharField(max_length=255, blank=True, null=True)
    e_verify = models.DateField(blank=True, null=True)
    entry_level_driver_training_date = models.DateField(blank=True, null=True)
    end_of_season_call = models.DateField(blank=True, null=True)
    emt = models.CharField(max_length=255, blank=True, null=True)
    emergency_contact2_relationship = models.CharField(max_length=255, blank=True, null=True)
    emergency_contact2_full_name = models.CharField(max_length=255, blank=True, null=True)
    _2018_iqc = models.CharField(max_length=255, blank=True, null=True)
    _2024_iqc = models.CharField(max_length=255, blank=True, null=True)
    allowances = models.IntegerField(blank=True, null=True)
    available_for_dispatch = models.DateField(blank=True, null=True)
    bonus_rate = models.IntegerField(blank=True, null=True)
    cell_phone_provider = models.CharField(max_length=255, blank=True, null=True)
    checkin_date = models.DateField(blank=True, null=True)
    currency_exp = models.DateField(blank=True, null=True)
    date_of_last_fire = models.IntegerField(blank=True, null=True)
    dispatch_category = models.CharField(max_length=255, blank=True, null=True)
    dispatch_center = models.CharField(max_length=255, blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=255, blank=True, null=True)
    emergency_contact1_cell_phone = models.IntegerField(blank=True, null=True)
    emergency_contact1_full_name = models.CharField(max_length=255, blank=True, null=True)
    emergency_contact1_relationship = models.CharField(max_length=255, blank=True, null=True)
    emergency_contact2_cell_phone = models.IntegerField(blank=True, null=True)




    # Enum field
    employee_type = models.CharField(
        max_length=20,
        choices=EmployeeType.choices,
        default=EmployeeType.NORMAL
    )

# Current Assigned Table
class CurrentAssigned(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()

# ID Table
class Id(models.Model):
    type = models.CharField(max_length=255)
    issue_date = models.DateField()
    expiration_date = models.DateField()
    number = models.IntegerField()
    link_pic = models.CharField(max_length=255)
    endorsement = models.CharField(max_length=255, null=True, blank=True)
    restriction = models.CharField(max_length=255, null=True, blank=True)

# Relationships
class Class(models.Model):
    course = models.ForeignKey('Course', on_delete=models.CASCADE)
    instructor = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name='classes_taught')

class Course(models.Model):
    name = models.CharField(max_length=255)
    governing_body = models.CharField(max_length=255)

class Student(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    enrolled_class = models.ForeignKey(Class, on_delete=models.CASCADE)

class NomexCheckOut(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateTimeField()
    pants_serial_number = models.CharField(max_length=255)
    shirt_serial_number = models.CharField(max_length=255)

class NomexCheckIn(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateTimeField()
    pants_serial_number = models.CharField(max_length=255)
    shirt_serial_number = models.CharField(max_length=255)


class MSPA(models.Model):
    issue_date = models.DateField()
    expiration_date = models.DateField()
    mspa_number = models.CharField(max_length=255)
    document_link = models.CharField(max_length=255)


class CrewTimeReport(models.Model):
    employee = models.ForeignKey('Employee', on_delete=models.CASCADE)
    document_link = models.CharField(max_length=255)


class EmploymentPacket(models.Model):
    packet_name = models.CharField(max_length=255)
    date_sent = models.DateField()
    date_signed = models.DateField()
    document_link = models.CharField(max_length=255)
    employee = models.ForeignKey('Employee', on_delete=models.CASCADE)


class IQCCard(models.Model):
    employee = models.ForeignKey('Employee', on_delete=models.CASCADE)
    position = models.CharField(max_length=255)
    pack_test = models.CharField(max_length=255)
    picture = models.CharField(max_length=255)
    date = models.DateField()


class TaskBook(models.Model):
    TASKBOOK_TYPE_CHOICES = [
        ('FFT1', 'FFT1'),
        ('ICT5', 'ICT5'),
        ('CRWB', 'CRWB'),
        ('ENGG', 'ENGG'),
    ]

    file_as = models.IntegerField()
    task_book_type = models.CharField(max_length=4, choices=TASKBOOK_TYPE_CHOICES)
    initiated_date = models.DateField()
    completed_date = models.DateField()
    final_evaluator = models.CharField(max_length=255)
    document_link = models.CharField(max_length=255)

class DispatchingStatus(models.Model):
    file_as = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='dispatches')
    date = models.DateTimeField()
    office_personnel = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='processed_dispatches')
    notes = models.TextField()
    positive_interaction = models.BooleanField()
    status = models.CharField(max_length=20, choices=DispatchStatus.choices)
    eta = models.DateTimeField()
    location = models.CharField(max_length=255)


class Interaction(models.Model):
    type_of_interaction = models.CharField(max_length=20, choices=InteractionType.choices)
    file_as = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='interactions')
    date = models.DateTimeField()
    office_personnel = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='logged_interactions')
    notes = models.TextField()
    positive_interaction = models.BooleanField()


class Availability(models.Model):
    file_as = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='availability_records')
    availability_status = models.CharField(max_length=50, choices=AvailabilityStatus.choices)
    date_of_change = models.DateTimeField()
    date_of_expected_future_change = models.DateField(null=True, blank=True)
    office_personnel = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='availability_changes')
    notes = models.TextField()


