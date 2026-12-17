import json
import getpass
import urllib.request
import urllib.error

token = getpass.getpass("Enter your Attio API token: ").strip()

url = "https://api.attio.com/v2/objects/companies/attributes"

request = urllib.request.Request(
    url,
    headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    },
)

try:
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.load(response)

    print("\nSUCCESS: Connected to Attio")
    print("\nSignalDesk attributes:\n")

    for attribute in result["data"]:
        if "signaldesk" in attribute["title"].lower():
            print("Name:", attribute["title"])
            print("API slug:", attribute["api_slug"])
            print("Type:", attribute["type"])
            print("-" * 40)

except urllib.error.HTTPError as error:
    print("HTTP error:", error.code)

except urllib.error.URLError:
    print("Connection failed. Check your internet connection.")