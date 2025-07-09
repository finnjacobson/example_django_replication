#!/bin/bash


echo "Commands:"
options=(
"repeatSyncParametersLogsCommand"
"updateLastModifiedContactsPrivserCommand"
"updateRecordsFromFireRunCommand"
"runUpdateFromExchangeCommand --ignore_diff_properties --update_all"
"runUpdateFromPrivserCommand --ignore_diff_properties"
"--run-syncdb"
"Exit"
)
select opt in "${options[@]}"
do
    case $opt in
        "repeatSyncParametersLogsCommand")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py repeatSyncParametersLogsCommand
            break
            ;;
        "updateLastModifiedContactsPrivserCommand")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py updateLastModifiedContactsPrivserCommand
            break
            ;;
        "updateRecordsFromFireRunCommand")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py updateRecordsFromFireRunCommand
            break
            ;;
        "runUpdateFromExchangeCommand --ignore_diff_properties --update_all")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py runUpdateFromExchangeCommand --ignore_diff_properties --update_all
            break
            ;;
        "runUpdateFromPrivserCommand --ignore_diff_properties")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py runUpdateFromPrivserCommand --ignore_diff_properties
            break
            ;;
        "--run-syncdb")
            source /home/ubuntu/Project/venv/bin/activate && cd /home/ubuntu/Project/app && python manage.py migrate --run-syncdb
            break
            ;;
        "Exit")
            echo "Exit"
            break
            ;;
        *) echo "Error: $REPLY";;
    esac
done
