- **REQ-04** An authenticated user shall be able to view their profile page, with their username, their team (including the images of any pokemon selected)

## LLDs 

- **REQ-04-01** An authenticated user's team should be visible on their profile page.
- **REQ-04-02** An authenticated user should be able to navigate to edit their team via a button

## Code Needed:
- /templates
  - adjustments to user_profile.html
- /models
  - models for:
    - team_pokemon
    - pokemon
      - Note: profile only displays pokemon and image, join data not required (id, name, dex no, image).
- /repositories
  - DAOs for:
    - team_pokemon
- /services
  - user_profile_service addition.
    - take user id, and return their team,
- app.py
  - Adjustments to the profile endpoint to call the user_profile_service
  