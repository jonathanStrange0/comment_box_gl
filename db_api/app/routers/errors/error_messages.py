from fastapi import  HTTPException, status

#missing parameter exception
def http_parameter_exception(parameter:str)-> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Missing required parameter: {parameter}"
    )

#not found exception
def http_not_found_exception(resource:str)-> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Could not find resource: {resource}"
    )

# Resource already exists exception
def http_already_exists_exception(resource:str)-> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"Resource already exists: {resource}"
    )

# generic error exception
def http_error_exception(error:str)-> HTTPException:
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Error: {error}"
    )