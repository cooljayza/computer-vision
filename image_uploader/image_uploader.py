import os
from typing import List
import json
import requests


def list_contents(path: str) -> List[str]:
    return os.listdir(path)


def get_directory_content(path: str) -> List:
    content = list_contents(path)

    image_names = [img for img in content if img.endswith('jpg')]
    congfig = [conf for conf in content if conf.endswith('json')][0]

    return [image_names, congfig]

def load_config(path:str, name:str) -> dict:
    with open(f"{path}/{name}") as f:
        data = f.readlines()
    
    return json.loads("\n".join(data))

def get_image_categories(config: dict, project_id:int) -> List[dict]:
    categories = config['categories']

    cats = []
    for cat in categories:
        cats.append({
            'project_id': project_id,
            'label': cat['name'],
            'category_id': cat['id']
        })

    return cats


def get_image_data(image: dict, project_id:int, stage: str) -> dict:
    return {
        'project_id': project_id,
        'stageAssignment': stage,
        'image_id': image['id']
    }

def get_annotation_data(annotation: dict, image_id: int, category_id: int) -> dict:
    return {
        'imageId': image_id,
        'classId': category_id,
        'boundingBox': annotation.get('bbox', []),
        'area': annotation.get('area', None),
        'mask': annotation.get('segmentation', []),
        'isCrowd': annotation.get('iscrowd', 0)
    }

train_path = 'C:/Users/JacobKhoza/Downloads/CV-CBI-MINING SAFETY.v3i.coco/train'
validate_path = 'C:/Users/JacobKhoza/Downloads/CV-CBI-MINING SAFETY.v3i.coco/test'
test_path = 'C:/Users/JacobKhoza/Downloads/ore.v1i.coco/test'
api_url = 'http://localhost:8000/api/v1'


stage_dict = { 
    #'Train': train_path,
    'Validate': validate_path,} # 'Test':  test_path }


def get_image_details(config:dict, image_name:str) -> dict:
    image = [img for img in config['images'] if img['file_name'] == image_name][0]

    annotations = [ann for ann in config['annotations'] if image['id'] == ann['image_id']]

    return [image, annotations]
    
categories_dict = {}
image_ids_dict = {}

def send_categories(config: dict, project_id) -> dict:
    categories = get_image_categories(config, project_id)
    global categories_dict
    for category in categories:
        if str(category['category_id']) in categories_dict:
            continue
        response = requests.post(f"{api_url}/prediction-classes", data=json.dumps(category))
        json_data = response.json()
        categories_dict[category['category_id']] = json_data['id']


def send_images_and_annotations(config:dict, image_names, stage: str, project_id: int):
    image_details_list = [get_image_details(config, img) for img in image_names]
    for img, annotations in image_details_list:
        send_image_and_annotations(img, annotations, stage, project_id)
    

def send_image_and_annotations(image: dict, annotaitons: List[dict], stage: str, project_id):
    global image_ids_dict
    with open(f"{stage_dict[stage]}/{image['file_name']}", 'rb') as f:
        details = get_image_data(image, project_id, stage)
        response = requests.post(f"{api_url}/images", data=details, files={'file': f})
        if not response.ok:
            raise ValueError(response.content)
        img_json = response.json()
        image_ids_dict[image['id']] = img_json['id']

        for annotation in annotaitons:
            category_id = categories_dict[annotation['category_id']]
            anno = get_annotation_data(annotation, img_json['id'], category_id)
            requests.post(f"{api_url}/image-annotations", json=anno)


PROJECT_ID = 2
for stage, path in stage_dict.items():
    print(f"Processing '{stage}' folder")
    images, config = get_directory_content(path)
    print('Loading configuration')
    config_dict = load_config(path, config)
    print('Sending Categories data')
    send_categories(config_dict, PROJECT_ID)
    print('Sending Images and Annotations data.')
    send_images_and_annotations(config_dict, images, stage, PROJECT_ID)

