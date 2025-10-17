import json
import time
import requests
import os
from datetime import datetime


class FusionBrainAPI:

    def __init__(self, url, api_key, secret_key):
        self.URL = url
        self.AUTH_HEADERS = {
            'X-Key': f'Key {api_key}',
            'X-Secret': f'Secret {secret_key}',
        }

    def get_pipeline(self):
        try:
            response = requests.get(self.URL + 'key/api/v1/pipelines', headers=self.AUTH_HEADERS)
            response.raise_for_status()
            data = response.json()
            return data[0]['id']
        except Exception as e:
            print(f"Error getting pipeline: {e}")
            return None

    def generate(self, prompt, pipeline_id, images=1, width=1024, height=1024):
        try:
            params = {
                "type": "GENERATE",
                "numImages": images,
                "width": width,
                "height": height,
                "generateParams": {
                    "query": f"{prompt}"
                }
            }

            data = {
                'pipeline_id': (None, pipeline_id),
                'params': (None, json.dumps(params), 'application/json')
            }
            response = requests.post(self.URL + 'key/api/v1/pipeline/run', headers=self.AUTH_HEADERS, files=data)
            response.raise_for_status()
            data = response.json()
            return data['uuid']
        except Exception as e:
            print(f"Error generating image: {e}")
            return None

    def check_generation(self, request_id, attempts=15, delay=10):
        try:
            while attempts > 0:
                response = requests.get(self.URL + 'key/api/v1/pipeline/status/' + request_id, headers=self.AUTH_HEADERS)
                response.raise_for_status()
                data = response.json()
                
                if data['status'] == 'DONE':
                    return data['result']['files']
                elif data['status'] == 'FAIL':
                    print(f"Generation failed: {data}")
                    return None

                attempts -= 1
                time.sleep(delay)
            return None
        except Exception as e:
            print(f"Error checking generation: {e}")
            return None

    def save_image(self, file_path, filename):
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            full_url = 'https://cdn.fusionbrain.ai/' + file_path
            response = requests.get(full_url)
            response.raise_for_status()
            with open(filename, 'wb') as f:
                f.write(response.content)
            return True
        except Exception as e:
            print(f"Error saving image: {e}")
            return False


def text_to_image(prompt, filename="generated_image.jpg"):
    try:
        api = FusionBrainAPI(
            'https://api-key.fusionbrain.ai/', 
            'D564CB9F4B7EEE5EA419CB8303836BDC', 
            '59AC184EF86C0AD097C1075AE6A09DFA'
        )
        
        pipeline_id = api.get_pipeline()
        if not pipeline_id:
            return False
            
        uuid = api.generate(prompt, pipeline_id)
        if not uuid:
            return False
            
        files = api.check_generation(uuid)
        
        if files:
            success = api.save_image(files[0], f"AI Telegram/{filename}")
            if success:
                print(f"Изображение сохранено в AI Telegram/{filename}")
                return True
        
        return False
        
    except Exception as e:
        print(f"Error in text_to_image: {e}")
        return False


if __name__ == '__main__':
    text_to_image("Красный спортивный автомобиль на закате", "car_sunset.jpg")