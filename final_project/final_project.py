import requests
import csv
import json
import datetime
import os

#establishes the earthquake url for the API
url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
#get date 30 days ago
starting_date = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")

#condtions for request to API
#we want geojson format with minimum of 4.5 earthquakes as 
#listed in requirements and from our starting date
params = {
    "format": "geojson",
    "minmagnitude": 4.5, 
    "starttime": starting_date
}

response =  requests.get(url, params=params)

#assigning the information to the data variable
data = response.json()

#only taking the features section from the data so we can 
#further look at earthquake info
earthquakes = data['features']

#only adding what we need from the earthquake api to our list
#using for loop
earthquake_records = []
for earthquake in earthquakes:
    magnitude = earthquake['properties']['mag']
    place = earthquake['properties']['place']
    time = earthquake['properties']['time']
    longitude = earthquake['geometry']['coordinates'][0]
    latitude = earthquake['geometry']['coordinates'][1]
    depth = earthquake['geometry']['coordinates'][2]
    event_id = earthquake['id']
    
    #assigning the names of attributes in our dictionary
    record = {
        "Magnitude": magnitude,
        "Place": place,
        "Time": time,
        "Longitude": longitude,
        "Latitude": latitude,
        "Depth": depth,
        "Event ID": event_id
    }
    #adding new created dictionary entry for each record to our larger records list
    earthquake_records.append(record)

print(len(earthquake_records))
print(earthquake_records[0])

#prevents existing records from being added again using unqiue IDs
existing_ids = set()
#check whether csv file exists and read if it does not exist create a new one
if os.path.exists('earthquake_data.csv'):
    with open('earthquake_data.csv', 'r', newline='', encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        #adding the unqiue ID to each row found
        for row in reader:
            existing_ids.add(row["Event ID"])
print(len(existing_ids))

new_records = 0
#defining column names to be added to csv correctly
fieldnames = ["Magnitude", "Place", "Time", "Longitude", "Latitude", "Depth", "Event ID"]
# Create the CSV if it does not exist and append only new earthquake records
with open('earthquake_data.csv', 'a', newline='', encoding="utf-8") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    #check if csv file is empty and write header if it is
    if os.stat('earthquake_data.csv').st_size == 0:
        writer.writeheader()
    # writing in new records if the ID previously did not exist
    for record in earthquake_records:
        if record["Event ID"] not in existing_ids:
            writer.writerow(record)
            new_records += 1
            existing_ids.add(record["Event ID"])
    print(f"Added {new_records} new records to earthquake_data.csv")


#ANALYSIS OF EARTHQUAKE DATA
#using the csv instead of the most recent API response because you want to 
#see the whole dataset for analysis rather than just the last 30 days
magnitudes = []
depths = []
    #open csv file and read in magnitudes and depths 
with open('earthquake_data.csv', 'r', newline='', encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        magnitudes.append(float(row["Magnitude"]))
        depths.append(float(row["Depth"]))
        
    #getting our different calculations 
    min_magnitude = min(magnitudes)
    max_magnitude = max(magnitudes)
    avg_magnitude = sum(magnitudes) / len(magnitudes)
    max_depth = max(depths)
    min_depth = min(depths)

    print (f"Minimum Magnitude: {min_magnitude}")
    print (f"Maximum Magnitude: {max_magnitude}")   
    print (f"Average Magnitude: {avg_magnitude}")
    print (f"Maximum Depth: {max_depth}")
    print (f"Minimum Depth: {min_depth}")

    magnitude_4 = 0
    magnitude_5 = 0
    magnitude_6 = 0 
    magnitude_7_plus = 0

    #count magnitudes in a for loop
    for magnitude in magnitudes:
        if magnitude >= 4.0 and magnitude < 5.0:
            magnitude_4 += 1
        elif magnitude >= 5.0 and magnitude < 6.0:
            magnitude_5 += 1
        elif magnitude >= 6.0 and magnitude < 7.0:
            magnitude_6 += 1
        elif magnitude >= 7.0:
            magnitude_7_plus += 1
print (f"Number of earthquakes with magnitude 4.0-4.9: {magnitude_4}")
print (f"Number of earthquakes with magnitude 5.0-5.9: {magnitude_5}")
print (f"Number of earthquakes with magnitude 6.0-6.9: {magnitude_6}")
print (f"Number of earthquakes with magnitude 7.0+: {magnitude_7_plus}")

results = {
    "total_earthquakes": len(magnitudes),
    "min_magnitude": min_magnitude,
    "max_magnitude": max_magnitude,
    "avg_magnitude": avg_magnitude,
    "max_depth": max_depth,
    "min_depth": min_depth,
    "magnitude_distribution": {
        "4.0-4.9": magnitude_4,
        "5.0-5.9": magnitude_5,
        "6.0-6.9": magnitude_6,
        "7.0+": magnitude_7_plus
    }
}

#saving our results dictionary to a json file so they are stored 
#seperately from the API results or the full earthquake data
json.dump(results, open("results.json", "w"), indent=4)
