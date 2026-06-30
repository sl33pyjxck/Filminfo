import sys
from app import app

client = app.test_client()
response = client.get('/?title=Frozen')
print("Status Code:", response.status_code)
# Print the rendered HTML to see what card is displayed
html = response.data.decode('utf-8')
if "Multiple matches found" in html:
    print("Found MULTIPLE MATCHES (Success)")
elif "Critic Summary" in html:
    print("Found CRITIC SUMMARY (Success)")
elif "No Movies Found" in html:
    print("Found NO MOVIES FOUND (Failure)")
else:
    print("Unknown state")
