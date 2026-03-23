import requests as re
#Zadanie 2

park_meters = re.get("http://www.poznan.pl/mim/plan/map_service.html?mtype=pub_transport&co=parking_meters")

if park_meters.status_code == 200:
    park_meters_data = park_meters.json()

    #Wyświetlenie wszystkich stref płątnego parkowania
    all_zone = []

    for zone in park_meters_data['features']:
        if zone['properties']['zone'] not in all_zone:
            all_zone.append(zone['properties']['zone'])

    zones_text = ", ".join(map(str, all_zone))
    print(f"Wszystkie strefy płatnego parkowania: {zones_text}")

    zone_with_street = {}
    #Wyświetlenie ulic w strefach bez powtórzeń
    for zone in park_meters_data['features']:
        zone_name = zone['properties']['zone']
        street_name = zone['properties']['street']
        if zone_name and street_name:
            if zone_name not in zone_with_street:
                zone_with_street[zone_name] = []

            if street_name not in zone_with_street[zone_name]:
                zone_with_street[zone_name].append(street_name)

    #Sortowanie ulic w każdej strefie
    for zone_name in zone_with_street:
        zone_with_street[zone_name].sort()

    zone_name = input("Jaką chcesz zobaczyć strefę?\n")
    streets = zone_with_street[zone_name]
    print(f"Strefa {zone_name} ({len(streets)} ulic):")
    for index, street in enumerate(streets, start=1):
        print(f"  {index}. {street}")
    print()

else:
    print("Strona nie działa poprawnie.")