The services module is intended for middleware needed by the controller. 
It should include repeatable functions, workflows with database interactions, and other
service-like features. 
Each one should work on an enum-signal system, returning the relevant status for the 
operation requests to the controller via an enum, along with any relevant data needed by
the controller for the operation. 
The controller should then execute returning code to the client based on the status returned. 
Must be registered in app.extensions