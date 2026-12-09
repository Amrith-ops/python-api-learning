Lesson learnt from the crud operation given above:

in case of path parameter, the parameter name defined in url must match with argument name in the method or handler
i don't have to build the response json, just return the python object --> that object is converted into json and sent as response, i don't have to define status in case of success scenarios
i don't have to convert the incoming json object to python object, pydantic is handling it
i don't have to validate the schema of the incoming object pydantic is handling and its sending error response automatically
if the incoming body has json, then method should have argument and datatype assigned to pydantic instance class
in case of filter, the filter is not defined in the path code, its defined in the handler code as arguments (this i don't know why)