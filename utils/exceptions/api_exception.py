import datetime

from rest_framework.exceptions import APIException


class ApiRequestException(APIException):
    status_code = 400
    default_detail = 'Service temporarily unavailable, try again later.'
    default_code = 400

    def __init__(self, message=None, status_code=None):
        if status_code:
            self.status_code = status_code
        if message is None:
            self.detail = ''
        else:
            self.detail = {
                'status': self.status_code,
                'message': message,
                'timestamp': datetime.datetime.now().isoformat()
            }

    class ExceptionEnum:
        APPOINTMENT_ALREADY_TAKEN = "APPOINTMENT_ALREADY_TAKEN"
        END_TIME_IS_BIGGER_THAN_START_TIME = "END_TIME_IS_BIGGER_THAN_START_TIME"
        ILLEGAL = "ILLEGAL"
