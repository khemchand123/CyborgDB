import logging
from cyborgdb import Client

logging.basicConfig(level=logging.DEBUG)

client = Client(
    base_url="http://localhost:8000",
    api_key="cyborg_7933cec208e44595b898cb7949937d27"
)

index_key = Client.generate_key()

index = client.create_index(
    index_name="my-documents-v2",
    index_key=index_key
)

print("Created index:", index.index_name)
