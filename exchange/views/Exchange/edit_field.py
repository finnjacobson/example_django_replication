from django.template.defaultfilters import random
from django.views import View
from django.http import JsonResponse
import json
import random, traceback

from exchange.models import Request_To_Exchange
from exchange.services.ExchangeService import ExchangeService

class ApiView(View):

    def get(self, request):
        # with open("responsesPOSTnew.txt", "w", encoding="utf-8") as file:
        #     file.write(str(request.body))
        # request.GET.get("val", None)

        json_string =  {
            "status" : "ok-tests: "+str(random.randint(1000, 9999))
        }

        # property_name_to_set = "Test 333"
        # # property_type_to_set = "String"
        # field_value_to_set = "t-334"
        # contact_email = "test10@automation.com"

        # property_name_to_set = "Driver's License Expiration Date"
        # # property_type_to_set = "SystemTime"
        # # property_type_to_set = "String"
        # field_value_to_set = "Driver's License Expiration Date"
        # contact_email = "dmytro.svietnoi@gmail.com"

        property_name_to_set = "phone_numbers"
        # property_type_to_set = "SystemTime"
        # property_type_to_set = "String"
        field_value_to_set = "+33444556"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "job_title"
        # property_type_to_set = "SystemTime"
        # property_type_to_set = "String"
        field_value_to_set = "Job test title24"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "Last Login LD"
        field_value_to_set = "10-22-2024 00:00:00"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "Manifest Date, 2024"
        field_value_to_set = "2022-11-22 00:00:00"
        contact_email = "Test10@Automation.com"

        # property_name_to_set = "phone_numbers"
        # # property_type_to_set = "SystemTime"
        # # property_type_to_set = "String"
        # field_value_to_set = "987654321"
        # contact_email = "Test10@Automation.com"

        exchange_service = ExchangeService()
        exchange_service.edit_field(property_name_to_set, field_value_to_set, contact_email)

        return JsonResponse(json_string)

    def post(self, request) -> JsonResponse:
        """
{"Job Title": "Job test title", "Crew 2023": "", "Crew 2024": "", "Pre-Season Crew": "", "Ready": "", "Emergency Contact 1: Full Name": "", "Legal First Name": "", "S-190": "", "Emergency Contact 1: Relationship to you": "", "Emergency Contact 1: Cell Phone": "", "Emergency Contact 1: Home Address": "", "Emergency Contact 1: Work Name-Address-Phone Number": "", "Emergency Contact 2: Full Name": "", "Emergency Contact 2: Relationship to You": "", "Emergency Contact 2: Cell Phone": "", "Emergency Contact 2: Home Address": "", "Emergency Contact 2: Work: Name-Address-Phone Number": "", "Emergency Contact: Special Instructions": "", "Emergency Contact: Number of Children": "", "S-190 Webinar": "", "MSPA Number": "", "Middle Name": "", "Rating": "", "Current: Study Status": "", "Emergency Contact: Number of Siblings": "", "Current School": "", "Ranking": "", "Relationship Status": "", "Current: Work Status": "", "L-180": "", "Current: Job": "", "Intend to work another Job": "", "Phone Number": "", "PandaDocPacket1": "", "test": "", "L-180 Webinar": "", "MSPA Expiration Date": "", "Manifest Date, 2022": "", "Prefered: # of Hours to Work Durring School Year": "", "What is the best part about the hiring process?": "", "Did you feel ready for your first dispatch after your training?": "", "Solutions": "", "Dispatch Status Update Time": "", "Drug Test Picture": "", "Rating of Crew 10 to 1": "", "Draw Amount": "", "Multi Line 67i80": "", "Single Dropdown 10l6e": "", "{{ custom_objects.chain_saws.model_saw }}": "", "Single Dropdown 9e1f": "", "MSPA Application Status": "", "S-130": "", "Step 2 Form": "", "Do you want to apply to fight Wildland Fires With Dust Busters Plus LLC?": "", "S-130 Online Component": "", "Email 2": "", "Medical Card Expiration Date": "", "Manifest Date, 2023": "", "Prefered: # of Hours to Work Durring Summer": "", "What is the worst part about the hiring process?": "", "What’s one change you would make that would improve the job?": "", "How did you hear about us?": "", "Current State Dispatching From": "", "ID 1 Front": "", "Draw Date": "", "E-Verify": "", "Drug Test, 2023, Preseason": "", "Drug Test, 2024, Preseason": "", "Identification Type": "", "Manifest Date, 2024": "2025-01-11", "Will you be at least 18 years old by this summer?": "", "Has Hello Sign": "", "MSPA Fingerprint Expiration": "", "DL Endorsements": "", "Last Fire": "", "What did you like most about your Field Training?": "", "What is the biggest advantage of working for Dust Busters Plus LLC?": "", "Do you have your S-190, L-180, S-130?": "", "Dispatch Call Status": "", "ID 2 Front": "", "IDs On File": "", "Current Lesson LD": "", "ICS Certification Date": "2025-01-11", "Are going to work for a different fire organization?": "", "DL Expiration Date": "", "Experience and LSA": "", "Availability For Dispatch": "", "What did you like least about the Field Training?": "", "What is the biggest disadvantage of working for Dust Busters?": "", "Do You Have Wildfire Experience": "", "ID 1 Back": "", "MSPA Signature Pages": "", "User ID LD": "", "What type of organization will you be transferring to": "", "DL Issue Date": "", "ICA Number": "", "Prefered: Date to Start Work": "", "What was the most unexpected part of the Field Training?": "", "What’s the most difficult part of your job?": "", "Message": "", "Dispatch Status Update Date": "", "ID 2 Back": "", "EMT": "", "Rate of Pay, 2024": "", "Bonus Rate, 2024": "", "Rate of Pay, 2023": "", "Now Show Winterization": "", "Records FFT2 Hotline Fires": "", "Records FFT2 Fire Days": "", "Records F1(T) Hotline Fires": "", "Last Login LD": "2024-10-20", "Dispatch Center": "", "Plans in Fire Other": "", "MSPA Status": "", "DL Restrictions": "", "Records F1(T) Fire Days": "", "Prefered: Day of Week to Work, Summer": "", "If you were to give one recommendation to Dust Busters to improve recruiting, what would it be?": "", "How are you feeling about the opportunity to help with Forest Fires?": "", "How can we help?": "", "Picture At Field Training": "", "First Aid Online": "", "First Aid Skills Session": "", "First Aid/CPR": "", "First Aid Instructor": "", "ICS100": "", "1 recomendation to Dust Busters to improve recruiting and retention what would it be": "", "DL State, Number": "", "MSPA Conviction Question 1:": "", "Prefered: Days of Week to Work, School Year": "", "Do you feel like you received adequate updates about the status of the fire season?": "", "If you were to give one recommendation to Dust Busters to improve retention, what would it be?": "", "Has Boots, Dispatching Field": "", "Color and Number": "", "Do you already have your S-190, L-180, and S-130?": "", "Current Course LD": "", "ICS700": "", "Biggest Advantage of othe Org": "", "MSPA Conviction Question 2:": "", "Citizenship Status": "", "Last Attempted Comm": "", "Were you satisfied with the level of communication with Dust Busters during the fire season?": "", "Is there any additional information that you think we should know?": "", "Pay Check: Total Draws": "", "ID Checked, Dispatching Field": "", "Pack Test Number": "", "Field Training Date": "", "Current Pack Test Date": "", "Current Refresher Date": "", "Last Lesson Completion Date LD": "", "Best and Worst part of hiring process": "", "Last Completed Comm": "", "Availability for Overtime": "", "SMS Consent": "", "Passport #": "", "If you could tell the owner one thing, what would it be?": "", "Do you have any questions that we can answer?": "", "MSPA Availability": "", "Pay Check: Total Deductions": "", "ETA, Late, Dispatch": "", "Drug Test Results": "", "User Name LD": "", "Under What Circumstances": "", "Personal Vehicle": "", "Passport Exp. Date": "", "Are you a Felon?": "", "2023 Closeout Call": "", "Is there something you wish you knew before starting your training?": "", "MSPA Appointments Location": "", "Pay Check: Notification Date": "", "Nomex Pants 1 Check Out": "", "Drug Test Date": "", "Emergency Contact: Significant Other: Full Name": "", "RT-130 Webinar 2023": "", "Final Comments": "", "Please discribe and work phone calling experience you have": "", "Passport Picture": "", "Is there something we could have done after your Field Training for you to be more prepared for the fire season?": "", "Pack Test 2024": "", "I am able to understand and speak English": "", "Gender": "", "Has a Current Divers License": "", "Pay Check: Total Hours Worked": "", "Nomex Pants 2 Check Out": "", "Need 2nd Form of ID": "", "Emergency Contact: Significant Other: Phone Number": "", "Emergency Contact: Significant Other: Home Address": "", "Emergency Contact: Significant Other: Work Name-Address-Phone Number": "", "Worst Part about the Job": "", "Emergency Contact: Biological Mother: Full Name": "", "Experience: Phone Calling": "", "RT-130 Webinar 2024": "", "Refresher 2024": "", "Added to Manual Dialer": "", "Pay Check: Net Paycheck Amount": "", "Nomex Shirt 1 Check Out": "", "Confirmed Real": "", "Emergency Contact: Biological Mother: Phone Number": "", "Emergency Contact: Biological Mother: Home Address": "", "Emergency Contact: Biological Mother: Work Name-Address-Phone Number": "", "How to improve the job": "", "S-212": "", "Emergency Contact: Biological Father: Full Name": "", "PandaDoc Packet 1 Status": "", "Experience: Administration Work": "", "Not Eligible to Work": "", "Pay Check: Total Earned/Paid": "", "Nomex Shirt 2 Check Out": "", "Pack Test Result": "", "Signature": "", "Emergency Contact: Biological Father: Mobile Number": "", "Emergency Contact: Biological Father: Home Address": "", "Emergency Contact: Biological Father: Work: Name-Address-Phone Number": "", "How are you feeling about the Oportunity to help with Forest Fires?": "", "S-131": "", "Emergency Contact: Sibling 1: Full Name": "", "Need To Review ICS 100 & 700 Certificates": "", "Days Prefered to Work Surring Summer": "", "Pay Check: Employee ID": "", "Records FFT1 Hotline Fires": "", "Crew Boss Potential": "", "Needs Boot Size": "", "Pack Test Time": "", "Emergency Contact: Sibling 1: Phone Number": "", "Emergency Contact: Sibling 1: Home Address": "", "Emergency Contact: Sibling 1: Work Name-Address-Phone Number": "", "Do you have enough information about the oportunity?": "", "PanadaDoc Packet 2": "", "Emergency Contact: Sibling 2: Full Name": "", "Resume": "", "Pay Check: Average Per HR": "", "Records FFT1 Fire Days": "", "Cropped Picture for Red Card": "", "Draw Type": "", "Witness": "", "RT-130 Webinar 2025": "", "Records CRWB(T) Hotline Fires": "", "Do you plan on competing the online course": "", "Red Card": "", "Shipping Address": "", "Records CRWB(T) Fire Days": "", "I9": "", "Signature of Instructor": "", "Instructor Name": "", "Expect to start Training Date": "", "Returning Employee Packet, 2023": "", "Single Dropdown 3oa3": "", "Records CRWB Hotline Fires": "", "Online Training Days": "", "S-230/290": "", "Records CRWB Fire Days": "", "Security Code": "", "Online Training Times": "", "S-230": "", "Manifest Date, 2021": "", "Drug Test, 2025, Preseason": "", "Opinion of Field Training": "", "S-290": "", "Manifest Date, 2025": "", "Date Returned / Date Picked Up": "", "Rental Truck Owner": "", "IS-200.b": "", "What did you like most about the Field Training?": "", "Shelter Deployment": "", "Tuck Information": "", "What did you hope to Accomplish Field Training": "", "Pack Test 2025": "", "Photo: Driver Front Corner": "", "Photo: Passenger Front Corner": "", "Photo: Passenger Back Corner": "", "Photo: Vin Sticker": "", "Photo: Driver Back Corner": "", "Damage?": "", "What ideas were most reinforced in field training": "", "Sawyer": "", "Photo: License Plate": "", "What was different than you expected in the field training": "", "Refresher 2025": "", "Photo: Any Damage": "", "Single Dropdown 87mc": "", "What didnt meet your expectations about the field training": "", "Known Issues / Maintenance Needed ": "", "Description of Damage": "", "TB, Sawyer, Initiated": "", "What changed about your perspective of the job after Field Training": "", "Check-in / Check-out": "", "TB, Sawyer, Updated": "", "Biggest Doubts after Field Training": "", "Remote WCFT": "", "TB, Sawyer, Completed": "", "What is the biggest disadvantage to working for Dust Busters Plus LLC": "", "Are the keys tagged?": "", "TB, FFT1, Initiated": "", "Full Vin#": "", "TB, FFT1, Updated": "", "Bed Length": "", "TB, FFT1, Completed": "", "Emergency Contact: Sibling 2: Phone Number": "", "Keys in Truck?": "", "TB, CRWB, Initiated": "", "Emergency Contact: Sibling 2: Home Address": "", "Fuel Type": "", "TB, CRWB, Updated": "", "Emergency Contact: Sibling 2: Work Name-Address-Phone Number": "", "Picture of Rear Backseat": "", "TB, CRWB, Completed": "", "Gas Gauge": "", "Additional Items": "", "Hub Caps": "", "Do you feel like your replacement crew members are adequately prepared & supplied on arrival?": "", "Do you feel like your refit is supplied fully & in a timely manner?": "", "Are your radio refit items functional upon arrival, as well as properly packed to prevent damage?": "", "Were you notified about ETA of incoming runners?": "", "Do refit crew members handle tools & issued items according to SOP?": "", "Was there any unprofessionalism from the refit staff that caused you issues with your work/ crew? If yes, please describe": "", "While keeping in mind that only items issued as medications & medical supplies by the company aare to be requested for the refit, are you satisfied with the quality/ quantity of issued items? ": "", "Upon return to the compound following a run, are you promptly provided with a refit & notified of it"s placement, as well as missing items? ": "", "Do you have any questions about the Evernote app?": "", "Are there any points in the refit process that you feel falls short of helpful? If yes, please describe": "", "What worked well with the refit process that you would want to continue?": "", "Are there items that you would like to see added for standard issue in future seasons?": "", "If the quantity of an item is not specified, do you feel like they are reasonably provided?": "", "Have you had any issues with your crew seeing a runner vehicle?": "", "Are your refit packages well wrapped & labeled?": "", "Are there any changes to the refit process you would like to be implemented or would be a benefit for the company?": "", "For saw specific items, have you received the accurate parts that match your need? Are there common mistakes in the supplied parts?": "", "Are the replacement saws you receive adequate and fully functional upon arrival?": "", "Did the Evernote app work well for you this season?": "", "Do your runners correctly follow all driving SOP"s and operate with competence?": "", "Is there a specific way/ time you would prefer to be notified of arrival/ specifics of your drop?": "", "Were the refit packages left for you while not present well hidden, clearly pictured, and safely placed?": "", "What are some common errors or issues you have noticed when receiving refits?": "", "Description of Item": "", "Signature of Borrower": "", "Signature of Company Representative": "", "Date of Return": "", "Estimated Replacement Cost of Item(s)": "", "Check Out Date": "", "contact_id": "olV8ESTkIxjTCdPD9peS", "first_name": "Test10", "last_name": "Automation", "full_name": "Test10 Automation", "email": "test10@automation.com", "phone": "+15415145566", "tags": "instagram applicant - no privser", "country": "US", "date_created": "2024-10-23T00:01:51.634Z", "date_of_birth": "1993-06-10T00:00:00.000Z", "full_address": "", "contact_type": "lead", "location": {"name": "Dust Busters Plus LLC", "address": "1551 S Bertelsen Rd", "city": "Eugene", "state": "OR", "country": "US", "postalCode": "97402", "fullAddress": "1551 S Bertelsen Rd, Eugene OR 97402", "id": "oCupZJEoKndmFk1XDVio"}, "workflow": {"id": "790fbca6-be0c-43a0-a3fd-395b9040659e", "name": ""Anything" Changed - new"}, "triggerData": {}, "contact": {"attributionSource": {"sessionSource": "CRM UI", "medium": "manual", "mediumId": None}, "lastAttributionSource": {}}, "attributionSource": {}, "customData": {"Current State Dispatching From": "", "Dispatch Call Status": "", "Dispatch Status Update Time": "", "Finger Print Experation": "", "First Aid Online": "", "First Aid Skills Session": "", "First Aid/CPR": "", "Medical Card Expiration Date": "", "Needs Boot Size": "", "ID Checked, Dispatching Field": "", "RT-130 Webinar 2024": "", "RT-130 Webinar 2025": "", "Ready": "", "Last Login LD": "2024-10-20", "Last Attempted Communication": "", "Last Communication with DB": "", "Has Boots, Dispatching Field": "", "MobilePhone": "(541) 514-5566", "job_title": "Job test title"}}
        """
        data = json.loads(request.body)
        response = handle_requested_data(data)

        return JsonResponse(response)

def handle_requested_data(data):

    exchange_service = ExchangeService()
    contact_email = data["email"]
    Request_To_Exchange(
        request=data,
        exchange_contacts=contact_email
    ).save()

    # TODO background задача обработки запросов из таблицы созданной выше

    custom_data_arr = data["customData"]
    for key, value in custom_data_arr.items():
        try:
            exchange_service.edit_field(key, value, contact_email)
        except Exception as e:
            return {"status": "error", "error": f"{e} + {traceback.format_exc()}"}

    return JsonResponse({'status': 'ok'}, status=200)
