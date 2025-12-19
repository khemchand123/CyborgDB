import logging
import os
import requests
import json
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    # Load environment variables from .env file
    load_dotenv()
    
    # API configuration
    # Use localhost if running on host, or pii-api if running in docker network
    api_url = os.getenv('PII_API_URL', 'http://localhost:5555')
    
    # Data to insert
    data = {
        "dict": [
            {"key": "ram", "value": "name_1"},
            {"key": "9099999", "value": "phoneNumber"},
            {"key": "sohna gurgaon harayan", "value": "address_1"},
            {"key": "faridbad gurgaon", "value": "address_2"}
        ]
    }

    logger.info(f"Sending {len(data['dict'])} items to {api_url}/insert...")
    
    try:
        response = requests.post(
            f"{api_url}/insert",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            logger.info(f"Success: {response.json()['message']}")
        else:
            logger.error(f"Failed to insert: {response.status_code} - {response.text}")
            
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        logger.info("Make sure the pii-lookup-api container is running.")

if __name__ == "__main__":
    main()
