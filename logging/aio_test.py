import aiohttp
import asyncio


async def make_authenticated_request():
    url = 'http://localhost:5080/api/default/default/_json'
    username = 'jonathan@commentbox.app'
    password = 'qxg7uPo2MelG8A96'

    auth = aiohttp.BasicAuth(username, password)
    headers = {'Authorization': auth.encode()}

    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=headers, json=[
            {
                'name': 'John',
                'age': 25,
                'country': 'USA',
                'email': 'john@example.com',
                'interests': ['programming', 'reading', 'traveling'],
                'is_student': True
            },
            {
                "Athlete": "wang  wong",
                "City": "hometwon",
                "Country": "CHN",
                "Discipline": "Swimming",
                "Sport": "Aquatics",
                "Year": 1896
            }
        ]) as response:
            # Handle the response as need# There is no variable `e` in the provided code, so it is not
            # doing anything.
            
            data = await response.json()
            print(data)

# Run the asynchronous function
asyncio.run(make_authenticated_request())
