from company.models import Employees
from privser.models import Custom_Fields
from synchronization.models.SyncDeliveryLogs import Sync_Delivery_Logs


class SyncDeliveryService:

    @staticmethod
    def handle_changed_properties_exchange(
            employee: Employees,
            changed_parameters: dict = None,
            target_system = None,
            modified_by = None
    ):
        """
        :param employee:
        :param changed_parameters: [key: exchange.Contacts_Prop, value]
        :return:
        """
        if changed_parameters is None:
            changed_parameters = {}

        for contacts_prop_instance, value in changed_parameters.items():
            custom_fields = None
            custom_fields_privser_name = None
            if target_system == "Privser":
                custom_fields = Custom_Fields.objects.filter(exchange_property=contacts_prop_instance).first()
                if custom_fields:
                    custom_fields_privser_name = custom_fields.privser_name

            Sync_Delivery_Logs.objects.create(
                email=employee.email,
                employee = employee,
                contacts_prop = contacts_prop_instance,
                privser_custom_fields = custom_fields,
                contacts_prop_name = contacts_prop_instance.property_name,
                privser_custom_fields_name = custom_fields_privser_name,
                old_value = "Сюда вставить old_value из old_parameters",
                new_value = value,
                target_system = target_system,
                body = {},
                modified_by = modified_by,
                status_code = "New"
            )