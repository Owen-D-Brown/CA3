The respositories module is responsible for housing the repository / DAO classes
These use corresponding models in ..models/ to run database queries, and return 
the model object back to the caller.
Intended flow is controller -> service -> repository. The controller should pass the db session and details down,
and the repository should bubble the model back up to the controller. Services may intercept
the model and cast it to a DTO for front end rendering.
Future features that have a need to interact with unimplemented tables will need to 
implement their relevant DAOs here, per table to be implemented. 
These methods are responsible for models, and take the active DB session from the controller->services layer.
Tests do not rely on repositories, instead using models with their own SQLAlchemy calls. 
DAOs must be registered in app.create_app, as app.extensions["daos"] {...}.