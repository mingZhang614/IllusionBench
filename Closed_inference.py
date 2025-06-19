from http import HTTPStatus
import dashscope
import os
import pickle
import time
import json
import argparse

def read_json_file(file_name):
    with open(file_name, "r") as json_file:
        data = json.load(json_file)
        return data

def inference(image_path, image_data):
    image_name = image_data['image_property']['image_name']
    image_file = os.path.join(image_path, image_name)
    for qa_num in range(len(image_data['qa_data'])):
        qa_dict = image_data['qa_data'][qa_num]
        if qa_dict['Question Type'] == 'TF':
            prompt_text = f"Check if the following description is correct, " \
                          f"just answer 'Ture' or 'False' or 'uncertain':'{qa_dict['Question']}'"
        elif qa_dict['Question Type'] == 'select':
            prompt_text = f"You will be given an image, a question, and some options. ' \
                          'You have to select the correct one. Do not explain your reasoning. ' \
                          'Answer with only the roma number that corresponds to the correct option.' \
                          'Do not repeat the entire answer.'{qa_dict['Question']}'"
        messages = [
            {
                "role": "user",
                "content": [
                    {"image": image_file},
                    {"text": prompt_text}
                ]
            }
        ]
        response = dashscope.MultiModalConversation.call(
            model='qwen-vl-max',
            max_tokens=100,
            messages=messages)
        if response.status_code == HTTPStatus.OK:
            model_answer = response.output.choices[0].message.content[0]
        else:
            model_answer = response.code

        qa_dict['Model Answer'] = model_answer
        image_data['qa_data'][qa_num] = qa_dict
        time.sleep(1)
    return image_data


def main():
    parser = argparse.ArgumentParser(description="Process video data.")
    parser.add_argument('--model_name', required=True, default='qwen-vl-max', help='Model name for test')
    parser.add_argument('--json_file', required=True, help='Path to the input JSON file.')
    parser.add_argument('--image_dir', required=True, help='Directory containing image files.')
    parser.add_argument('--output_file', required=True, help='Path to the output JSON file.')
    parser.add_argument('--api_key', required=True, help='API key.')
    args = parser.parse_args()

    dashscope.api_key = args.api_key
    model_name = args.model_name
    image_dir = args.image_dir
    IllusionBench_json_path = args.json_file
    save_path = args.output_file

    images_QA = read_json_file(IllusionBench_json_path)

    if not os.path.exists(save_path):
        os.makedirs(save_path)
    save_file = os.path.join(save_path, f'{model_name}-Closed-inference_result.pkl')

    all_qa_data = {}
    for image_data in images_QA:
        image_name = image_data['image_property']['image_name']
        inference_result = inference(image_dir, image_data)
        all_qa_data.update({image_name: inference_result})

    with open(save_file, 'wb') as f:
        pickle.dump(all_qa_data, f)

if __name__ == "__main__":
        main()