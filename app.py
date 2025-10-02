from flask import Flask, request, render_template
import requests
import time

app = Flask(__name__)

API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6Ijc4ZDYwOGFiN2ZlMDQ2NDE4NzQxZjg2ODMzNGM1NTBiIiwiaCI6Im11cm11cjY0In0="

ngos = [
    {"name": "Ek Pahel NGO", "address": "Fatehabad Road, Agra, Uttar Pradesh, India"},
    {"name": "Sarvkalyan Jankalyan Charitable Trust", "address": "Shahganj, Agra, Uttar Pradesh, India"},
    {"name": "Indian Dreams Foundation", "address": "Dayal Bagh, Agra, Uttar Pradesh, India"},
    {"name": "Aaradhana Sanstha", "address": "Tajganj Road, Agra, Uttar Pradesh, India"},
    {"name": "Snehalaya NGO", "address": "Shahganj, Agra, Uttar Pradesh, India"},
    {"name": "Help Agra Foundation", "address": "Dayalbagh, Agra, Uttar Pradesh, India"}
]

def get_coordinates(address):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": address, "format": "json"}
    headers = {"User-Agent": "FoodDonationApp/1.0"}
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
    except:
        pass
    return None

def get_distances(origin, destinations):
    destinations = [d for d in destinations if d is not None]
    if not destinations:
        return []

    url = "https://api.openrouteservice.org/v2/matrix/driving-car"
    headers = {"Authorization": API_KEY, "Content-Type": "application/json"}
    
    coords = [origin] + destinations
    data = {"locations": coords, "metrics": ["distance", "duration"]}

    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 200:
        matrix = response.json()
        distances = []
        for i, dest in enumerate(destinations, start=1):
            distance_val = matrix["distances"][0][i]
            duration_val = matrix["durations"][0][i]
            distances.append({
                "location": dest,
                "distance": distance_val / 1000,
                "duration": duration_val / 60
            })
        return distances
    return []

@app.route("/", methods=["GET", "POST"])
def index():
    results = []
    error = ""
    if request.method == "POST":
        restaurant_address = request.form.get("restaurant_address")
        coords = get_coordinates(restaurant_address)
        time.sleep(1)

        if not coords:
            error = "Could not fetch coordinates for the given address."
        else:
            origin = [coords[1], coords[0]]  # [lon, lat]
            ngo_coords = []
            valid_ngo_names = []

            for ngo in ngos:
                ngo_coord = get_coordinates(ngo["address"])
                time.sleep(1)
                if ngo_coord:
                    ngo_coords.append([ngo_coord[1], ngo_coord[0]])
                    valid_ngo_names.append(ngo["name"])

            distances = get_distances(origin, ngo_coords)
            results = [
                {"name": name, "distance": dist["distance"], "duration": dist["duration"]}
                for name, dist in zip(valid_ngo_names, distances)
                if dist["distance"] <= 5
            ]

            results.sort(key=lambda x: x["distance"])

    return render_template("index.html", results=results, error=error)

if __name__ == "__main__":
    app.run(debug=True)
