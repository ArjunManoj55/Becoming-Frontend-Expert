import urllib.request

def get_weather_data(location: str) -> str:
    """
    fetches the weather for a given location

    Args:
    location(str): the city of location name 
    
    Returns:
    str: weather information for the location

    """

    try:
        url = f"https://wttr.in/{location}?format=3"

        with urllib.request.urlopen(url) as response:
            result = response.read().decode('utf-8').strip()

        return result

    except Exception as e:
        return f"Error: {e}"

# weather = get_weather_data("New-York")
# print(weather)



    
