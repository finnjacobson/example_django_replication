# https://dbdiagram.io/d/67463e5de9daa85acacf7d52
from enum import Enum

from django.db import models


class DispatchStatus(Enum):
    AVAILABLE = "Available"
    ACCEPTED_DISPATCH = "AcceptedDispatch"
    DENIED_DISPATCH = "DeniedDispatch"
    NO_RESPONSE_DISPATCH = "NoResponseDispatch"
    IN_ROUTE = "InRoute"
    CHECKED_IN = "CheckedIn"
    ON_FIRE = "OnFire"
    NOT_AVAILABLE = "NotAvailable"
    AVAILABLE_AT_FUTURE_DATE = "AvailableAtFutureDate"


class Types(Enum):
    AVAILABLE = "Available"
    ACCEPTED_DISPATCH = "AcceptedDispatch"
    DENIED_DISPATCH = "DeniedDispatch"
    NO_RESPONSE_DISPATCH = "NoResponseDispatch"
    IN_ROUTE = "InRoute"
    CHECKED_IN = "CheckedIn"
    ON_FIRE = "OnFire"
    NOT_AVAILABLE = "NotAvailable"
    AVAILABLE_AT_FUTURE_DATE = "AvailableAtFutureDate"


class EmergencyContactType(Enum):
    CELL_PHONE = "Cell Phone"
    PHONE_WORK = "Phone Work"
    PHONE_HOME = "Phone Home"
    EMAIL = "Email Address"
    ADDRESS = "Address"
    COMPANY_NAME = "Company Name"
    COMPANY_ADDRESS = "Company Address"
    CITY_STATE = "City, State"
    FULL_NAME = "Full Name"
    RELATIONSHIP = "Relationship"


class InteractionType(Enum):
    SENT_TEXT = "SentText"
    RECEIVED_TEXT = "ReceivedText"
    CALLED_NO_ANSWER = "CalledNoAnswer"
    CALLED_ANSWERED = "CalledAnswered"
    EMAIL_SENT = "EmailSent"
    EMAIL_RECEIVED = "EmailReceived"
    WHATSAPP_SENT = "WhatsAppSent"
    WHATSAPP_RECEIVED = "WhatsAppReceived"


class TaskBookType(Enum):
    FFT1 = "FFT1"
    ICT5 = "ICT5"
    CRWB = "CRWB"
    ENGG = "ENGG"
    SAWYER = "Sawyer"


class AvailabilityStatus(Enum):
    DONE_FOR_SEASON = "DoneForSeason"
    NOT_WORKING_THIS_YEAR = "NotWorkingThisYear"
    AVAILABLE = "Available"
    NO_RESPONSE = "NoResponse"
    NOT_CURRENTLY_AVAILABLE = "NotCurrentlyAvailable"
    NOT_INTERESTED = "NotInterested"
    NOT_ELIGIBLE_TO_WORK = "NotEligibleToWork"
    LEFT_EARLY = "LeftEarly"
    NEEDS_REVIEW = "NeedsReview"
    TRANSFER = "Transfer"
    D_RATED = "DRated"


class TrainingClassType(Enum):
    S_130 = "S_130"
    S_131 = "S_131"
    PACK_TEST = "PackTest"
    L_180 = "L_180"
    S_190 = "S_190"
    S_212 = "S_212"
    S_230 = "S_230"
    S_290 = "S_290"
    I_100 = "I_100"
    I_700 = "I_700"
    I_200 = "I_200"
    M_410 = "M_410"
    DRIVER_TRAINING = "DriverTraining"


class JobTitle(Enum):
    FFT2 = "FFT2"
    FFT1 = "FFT1"
    CRWB = "CRWB"
    REP = "REP"
    CRWBT = "CRWBT"
    FFT1T = "FFT1T"
    ENGB = "ENGB"
    ENGBT = "ENGBT"


class EmployeeType(Enum):
    NORMAL = "Normal"
    INSTRUCTOR = "Instructor"
    SQUAD_BOSS = "SquadBoss"
    CREW_BOSS = "CrewBoss"


class Hotline(Enum):
    HOTLINE = "Hotline"
    LINE_CONSTRUCTION = "Line Construction"
    BLANK = "Blank"
    NA = "N/A"


class Employees(models.Model):
    class StatusCode(models.IntegerChoices):
        NEW = 0, "New"
        IN_PROGRESS = 1, "In Progress"
        COMPLETED = 5, "Completed"
        CANCELED = 19, "Canceled"
        ERROR = 400, "Error"

    id = models.AutoField(primary_key=True)
    email = models.EmailField(max_length=255, unique=True)
    type = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in EmployeeType],
        default=None,
        blank=True,
        null=True
    )
    contact_id = models.CharField(max_length=255, unique=False)  # Should be unique, but Exchange has non-unique IDs: unique=True
    last_modified_name = models.CharField(max_length=255, blank=True, null=True)
    last_modified_time = models.DateTimeField()
    status_code = models.PositiveSmallIntegerField(choices=StatusCode, default=StatusCode.NEW)
    test = models.SmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = " Employee"
        verbose_name_plural = " Employees"
        unique_together = ('email', 'contact_id')

    def updated_at_readable(self):
        return self.updated_at.strftime("%d-%m-%Y %H:%M:%S")

    updated_at_readable.short_description = "Updated"

    def __str__(self):
        if len(self.email) > 36:
            return f"{self.email[:36]}..."
        return self.email
        # return self.email if self.email is not None else "None"


class ContactsExchange(Employees):
    class Meta:
        app_label = "exchange"
        proxy = True
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"


class EmergencyContact(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="emergency_contact_entries_as_employee"
    )
    relationship = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="emergency_contact_entries_as_relationship"
    )
    type = models.CharField(
        max_length=50,
        choices=[(type.name, type.value) for type in EmergencyContactType],
        default=None,
        blank=True,
        null=True
    )
    relation_to_you = models.CharField(max_length=255, blank=True, null=True)
    is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Emergency Contact"
        verbose_name_plural = "Emergency Contacts"

    def __str__(self):
        return f"type: {self.type}, employee: {self.employee}"


class MSPA(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="mspa_entries"
    )
    issue_date = models.DateTimeField(blank=True, null=True)
    expiration_date = models.DateTimeField(blank=True, null=True)
    expiration_date_temporary = models.CharField(max_length=255, blank=True, null=True)
    MSPA_number = models.CharField(max_length=255, blank=True, null=True)
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "MSPA"
        verbose_name_plural = "MSPA"

    def __str__(self):
        return f"number: {self.MSPA_number}, employee: {self.employee}"


class IdentificationDocuments(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="identification_documents_entries"
    )
    type = models.CharField(max_length=255, blank=True, null=True)
    issue_date = models.DateTimeField(blank=True, null=True)
    expiration_date = models.DateTimeField(blank=True, null=True)
    expiration_date_temporary = models.CharField(max_length=255, blank=True, null=True)
    number = models.CharField(max_length=255, blank=True, null=True)
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    endorsement = models.CharField(max_length=255, blank=True, null=True)
    restriction = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Identification Document"
        verbose_name_plural = "Identification Documents"

    def __str__(self):
        return f"type: {self.type}, employee: {self.employee}"


class DispatchingStatus(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="dispatching_status_entries"
    )
    date = models.DateTimeField(blank=True, null=True)
    time_temporary = models.CharField(max_length=50, blank=True, null=True)
    # office_personnel = models.IntegerField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    positive_interaction = models.BooleanField(default=False)
    dispatch_status = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in DispatchStatus],
        default=None,
        blank=True,
        null=True
    )
    dispatch_call_status_temporary = models.CharField(max_length=50, blank=True, null=True)
    dispatch_category_temporary = models.CharField(max_length=50, blank=True, null=True)
    ETA = models.DateTimeField(blank=True, null=True)
    ETA_temporary = models.CharField(max_length=50, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Dispatching status"
        verbose_name_plural = "Dispatching statuses"

    def __str__(self):
        return f"status: {self.dispatch_status}, employee: {self.employee}"


class CompanyManifest(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="company_manifest_entries"
    )
    year = models.IntegerField(blank=True, null=True)
    date_temporary = models.DateField(blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Manifest"
        verbose_name_plural = "Manifests"

    def __str__(self):
        return f"year: {self.year}, date: {self.date_temporary}, employee: {self.employee}"


class DrugTest(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="drug_test_entries"
    )
    date = models.DateField(blank=True, null=True)
    val_temporary = models.CharField(max_length=50, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Drug Test"
        verbose_name_plural = "Drug Tests"

    def __str__(self):
        return f"date: {self.date}, val: {self.val_temporary}, employee: {self.employee}"


class NomexCheckOut(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="nomex_checkout_entries"
    )
    date = models.DateTimeField(blank=True, null=True)
    pants_serial_number = models.CharField(max_length=255, blank=True, null=True)
    shirt_serial_number = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Nomex CheckOut"
        verbose_name_plural = "Nomex CheckOut"

    def __str__(self):
        return f"pants: {self.pants_serial_number}, shirt: {self.shirt_serial_number}, employee: {self.employee}"


class NomexCheckIn(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="nomex_checkin_entries"
    )
    date = models.DateTimeField(blank=True, null=True)
    pants_serial_number = models.CharField(max_length=255, blank=True, null=True)
    shirt_serial_number = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Nomex CheckIn"
        verbose_name_plural = "Nomex CheckIn"

    def __str__(self):
        return f"pants: {self.pants_serial_number}, shirt: {self.shirt_serial_number}, employee: {self.employee}"


class EmploymentPacket(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="employment_packet_entries"
    )
    packet_name = models.CharField(max_length=255, blank=True, null=True)
    date_sent = models.DateTimeField(blank=True, null=True)
    date_signed = models.DateTimeField(blank=True, null=True)
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Employment Packet"
        verbose_name_plural = "Employment Packets"

    def __str__(self):
        return f"name: {self.packet_name}, employee: {self.employee}"


class IQCCard(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="IQC_card_entries"
    )
    position = models.CharField(max_length=255, blank=True, null=True)
    pack_test = models.CharField(max_length=255, blank=True, null=True)
    picture = models.CharField(max_length=255, blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "IQC Card"
        verbose_name_plural = "IQC Cards"

    def __str__(self):
        return f"position: {self.position}, pack: {self.pack_test}, employee: {self.employee}"


class Interaction(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="interaction_entries"
    )
    type_of_interaction = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in InteractionType],
        default=None,
        blank=True,
        null=True
    )
    date = models.DateTimeField(blank=True, null=True)
    # office_personnel = models.IntegerField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    negative_interaction = models.BooleanField(default=False)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Interaction"
        verbose_name_plural = "Interactions"

    def __str__(self):
        return f"type: {self.type_of_interaction}, employee: {self.employee}"


class TaskBook(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="task_book_entries"
    )
    type_of_taskbook = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in TaskBookType],
        default=None,
        blank=True,
        null=True
    )
    initiated_date = models.DateField(blank=True, null=True)
    completed_date = models.DateField(blank=True, null=True)
    updated_date = models.DateField(blank=True, null=True)
    final_evaluator = models.CharField(max_length=255, blank=True, null=True)
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "TaskBook"
        verbose_name_plural = "TaskBooks"

    def __str__(self):
        return f"type: {self.type_of_taskbook}, employee: {self.employee}"


class Availability(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="availability_entries"
    )
    availability_status = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in AvailabilityStatus],
        default=None,
        blank=True,
        null=True
    )
    date_of_change = models.DateTimeField(blank=True, null=True)
    date_of_expected_future_change = models.DateField(blank=True, null=True)
    # office_personnel = models.IntegerField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Availability"
        verbose_name_plural = "Availabilities"

    def __str__(self):
        return f"employee: {self.employee}, status: {self.availability_status}"


class CurrentAssigned(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="current_assigned_entries"
    )
    date = models.DateField(blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Current Assigned"
        verbose_name_plural = "Current Assigned"

    def __str__(self):
        return f"employee: {self.employee}"


class Course(models.Model):
    id = models.AutoField(primary_key=True)
    training_class_type = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in TrainingClassType],
        default=None,
        blank=True,
        null=True
    )
    inperson_required = models.BooleanField(default=False)
    governing_body = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "training"
        verbose_name = "Course"
        verbose_name_plural = "Courses"

    def __str__(self):
        return f"{self.training_class_type}, {self.governing_body}"


class TrainingClass(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="training_class_entries_as_employee"
    )
    instructor = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="training_class_entries_as_instructor",
        blank=True, null=True
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="training_class_entries",
        blank=True, null=True
    )
    test_score = models.IntegerField(blank=True, null=True)
    inperson_component = models.DateField(blank=True, null=True)
    online_component = models.DateField(blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "training"
        verbose_name = "Class"
        verbose_name_plural = "Classes"

    def __str__(self):
        return f"{self.course}, {self.instructor}"


class Student(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="student_entries"
    )
    training_class = models.ForeignKey(
        TrainingClass,
        on_delete=models.CASCADE,
        related_name="student_entries"
    )
    test_score = models.IntegerField(blank=True, null=True)
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        # Этот параметр указывает Django не управлять созданием, удалением и миграциями таблицы.
        # managed = False
        # сохранить старую таблицу и просто изменить приложение, в котором модель отображается
        # db_table = 'old_app_mymodel'
        app_label = "training"
        verbose_name = "Student"
        verbose_name_plural = "Students"

    def __str__(self):
        return f"Class: {self.training_class}, Student: {self.employee}"


class RateOfPay(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="rate_of_pay_entries"
    )
    base_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    bonus_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    office_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    year_temporary = models.CharField(max_length=50, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Rate Of Pay"
        verbose_name_plural = "Rate Of Pay"

    def __str__(self):
        return f"employee: {self.employee}, base_rate: {self.base_rate}"


class Fire(models.Model):
    id = models.AutoField(primary_key=True)
    fire_number = models.CharField(max_length=255, blank=True, null=True)
    incident_name = models.CharField(max_length=255, blank=True, null=True)
    incident_type = models.IntegerField(blank=True, null=True)
    agency = models.CharField(max_length=255, blank=True, null=True)
    state = models.CharField(max_length=255, blank=True, null=True)
    reliability_leaving = models.IntegerField(blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Fire"
        verbose_name_plural = "Fires"

    def __str__(self):
        return f"{self.fire_number}, {self.incident_name}, {self.incident_type}"


class Crew(models.Model):
    id = models.AutoField(primary_key=True)
    crew_name = models.CharField(max_length=255, blank=True, null=True)
    fire = models.ForeignKey(
        Fire,
        on_delete=models.CASCADE,
        related_name="crew_entries",
        blank=True, null=True
    )
    c_number = models.IntegerField(blank=True, null=True)
    contract = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Crew"
        verbose_name_plural = "Crews"
        unique_together = ('fire', 'c_number')

    def __str__(self):
        return f"{self.c_number}, {self.contract}, fire: {self.fire}"


class FireRun(models.Model):
    id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="fire_run_entries",
        blank=True, null=True
    )
    crew = models.ForeignKey(
        Crew,
        on_delete=models.CASCADE,
        related_name="fire_run_entries"
    )
    CRWB_potential = models.CharField(max_length=255, blank=True, null=True)
    rating = models.CharField(max_length=10, blank=True, null=True)
    ranking = models.CharField(max_length=10, blank=True, null=True)
    professionalism_rating = models.CharField(max_length=10, blank=True, null=True)
    attitude_rating = models.CharField(max_length=10, blank=True, null=True)
    sawyer_rating = models.CharField(max_length=10, blank=True, null=True)
    month_year = models.CharField(max_length=255, blank=True, null=True)
    hotline_shifts = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Fire Run"
        verbose_name_plural = "Fire Run"

    def __str__(self):
        return f"{self.crew}, {self.rating}"


class CrewTimeReport(models.Model):
    id = models.AutoField(primary_key=True)
    crew = models.ForeignKey(
        Crew,
        on_delete=models.CASCADE,
        related_name="crew_time_report_entries",
        blank=True, null=True
    )
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    hotline_in_remarks = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Crew Time Report"
        verbose_name_plural = "Crew Time Reports"

    def __str__(self):
        return f"FireRun: {self.crew}"


class Evaluation(models.Model):
    id = models.AutoField(primary_key=True)
    crew = models.ForeignKey(
        Crew,
        on_delete=models.CASCADE,
        related_name="evaluation_entries",
        blank=True, null=True
    )
    rated_by = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateTimeField(blank=True, null=True)
    hotline = models.CharField(
        max_length=50,
        choices=[(type.name, type.value) for type in Hotline],
        default=None,
        blank=True,
        null=True
    )
    link_to_document = models.URLField(max_length=255, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Evaluation"
        verbose_name_plural = "Evaluations"

    def __str__(self):
        return f"FireRun: {self.crew}"


class DayOnFire(models.Model):
    id = models.AutoField(primary_key=True)
    fire_run = models.ForeignKey(
        FireRun,
        on_delete=models.CASCADE,
        related_name="day_on_fire_entries"
    )
    crew_time_report = models.ForeignKey(
        CrewTimeReport,
        on_delete=models.CASCADE,
        related_name="day_on_fire_entries"
    )
    job_title = models.CharField(
        max_length=50,
        choices=[(status.name, status.value) for status in JobTitle],
        default=None,
        blank=True,
        null=True
    )
    clockin1 = models.DateTimeField(blank=True, null=True)
    clockout1 = models.DateTimeField(blank=True, null=True)
    clockin2 = models.DateTimeField(blank=True, null=True)
    clockout2 = models.DateTimeField(blank=True, null=True)
    hours_per_day = models.IntegerField(blank=True, null=True)
    CTR_picture = models.CharField(max_length=255, blank=True, null=True)
    # is_primary = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        app_label = "firecrew"
        verbose_name = "Day On Fire"
        verbose_name_plural = "Days On Fire"

    def __str__(self):
        return f"FireRun: {self.fire_run}, {self.job_title}"
