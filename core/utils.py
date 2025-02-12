from datetime import datetime
import os

def model_directory_path(instance, filename):
    model_name = instance.__class__.__name__.lower()
    current_time = datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
    return os.path.join(model_name, current_time, filename)