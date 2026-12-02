- **REQ-05** An authenticated user shall be able to edit their team of pokemon. 

## LLDs
system shall reject and accept valid malformed payloads
system redirects unauthed users to /login if they try reach the endpoint

REQ-05-01 An authenticated user shall be able to choose six pokemon from the database, one for each team slot. 
REQ-05-02 AN authenticated user shall be able to choose each of the pokemon's four moves, with selection being optional. 
REQ-05-03 An authenticated user shall be able to choose each of the pokemon's nature. 
REQ-05-04 An authenticated user shall be able to choose each of the pokemon's abilities. 
REQ-05-05 An authenticated user shall be able to invest up to 66 points across each pokemon's stat pool - adding on top of each pokemon's base stats. 
REQ-05-06 An authenticated user shall be able to save their changes, persisting their choices to the backend, returning them to their profile page. 
REQ-05-07 An authenticated user shall be able to cancel, reverting changes and returning them to their profile page.

## Code Needed

- /templates
  - edit_team.html
- /models
  - Models for:
    - Table objects for the moves and abilities lookup tables
    - team_pokemon expanded
    - pokemon_expanded
    - move
    - ability
    - nature