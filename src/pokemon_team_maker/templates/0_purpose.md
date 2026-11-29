Templates is a simple directory containing the SSR templates. Our front end/view runs
off of Jinja, built in to Flash. These template pages are rendered on the server and returned to the client. 
For future implementation each page should contain a field for an "error" code. 
All templates with dangerous operation functionality (put, post, delete) must include
a hidden csrf token in the submitted payload. 