import json
import folium
import requests
from geopy.distance import lonlat, distance
import os
from dotenv import load_dotenv


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(base_url, params={
        "geocode": address,
        "apikey": apikey,
        "format": "json",
    })
    response.raise_for_status()
    found_places = response.json()['response']['GeoObjectCollection']['featureMember']

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant['GeoObject']['Point']['pos'].split(" ")
    return lon, lat


def get_cafes_with_dictance():
    load_dotenv()
    apikey = os.getenv("APIKEY")
    person_place = input("Где вы находитесь? ")
    person_coord = fetch_coordinates(apikey, person_place)

    with open(r"D:\Pyton project\Coffe_map_lsn8\coffee.json", "r", encoding="CP1251") as coffee_shop_data:
        coffee_shop_data_contents = json.load(coffee_shop_data)
        coffee_data_coord = []

        for coffee_shop in range(len(coffee_shop_data_contents)):
            coffee_shop_coord = coffee_shop_data_contents[coffee_shop]["geoData"]["coordinates"]

            coffee_shop_distance = {
                "title": coffee_shop_data_contents[coffee_shop]["Name"],
                "distance": distance(lonlat(*person_coord), lonlat(*coffee_shop_coord)).km,
                "latitude": coffee_shop_data_contents[coffee_shop]["geoData"]["coordinates"][0],
                "longitude": coffee_shop_data_contents[coffee_shop]["geoData"]["coordinates"][1]
            }

            coffee_data_coord.append(coffee_shop_distance)
        return coffee_data_coord, person_coord


def get_nearest_cafes(coffee_data_coord):
    sorted_coffee_data_coord = sorted(coffee_data_coord, key=lambda x: x['distance'])
    nearest_coffee_shop = []

    for cafe in range(5):
        nearest_coffee_shop.append(sorted_coffee_data_coord[cafe])
    return nearest_coffee_shop


def create_cafe_map(nearest_coffee_shop, person_coord):
    person_lat, person_lon = float(person_coord[1]), float(person_coord[0])
    m = folium.Map(location=[person_lat, person_lon], zoom_start=12)
    folium.Marker(
        location=[person_lat, person_lon],
        tooltip="Вы сейчас тут",
        icon=folium.Icon(color='green', icon='star')
    ).add_to(m)

    for cafe in nearest_coffee_shop:
        cafe_lat, cafe_lon = cafe["longitude"], cafe["latitude"]
        folium.Marker(
            location=[cafe_lat, cafe_lon],
            tooltip=cafe["title"],
            icon=folium.Icon(color='blue', icon='ok')
        ).add_to(m)
    m.save("map.html")
    return m


def main():
    coffee_data_coord, person_coord = get_cafes_with_dictance()
    nearest_coffe_shop = get_nearest_cafes(coffee_data_coord)
    create_cafe_map(nearest_coffe_shop, person_coord)


if __name__ == '__main__':
    main()



