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
    qa_data = image_data['qa_data']

    open_ended_question = [
        'Please provide a description of content in this image. Use concise language',
        'Is there a visual illusion in the image? If so, please explain the reason for the illusion. Use concise language',
    ]

    prompt_text = open_ended_question[0]
    question_type = 'Semantic_Content_description'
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
        messages=messages)
    if response.status_code == HTTPStatus.OK:
        model_answer = response.output.choices[0].message.content[0]
    else:
        model_answer = response.code

    qa_data.append({
        'Question': prompt_text,
        'Question Type': question_type,
        'Model Answer': model_answer,
        'Correct Answer': ''
    })
    time.sleep(1)
    
    

    prompt_text = open_ended_question[1]
    question_type = 'Illusion_description'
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
        messages=messages)
    if response.status_code == HTTPStatus.OK:
        model_answer = response.output.choices[0].message.content[0]
    else:
        model_answer = response.code

    qa_data.append({
        'Question': prompt_text,
        'Question Type': question_type,
        'Model Answer': model_answer,
        'Correct Answer': ''
    })
    time.sleep(1)

    messages.append({"role": "system", "content": [{'text': model_answer['text']}]})
    prompt_text = open_ended_question[0]
    messages.append({"role": "user", "content": [{"text": prompt_text}]})
    question_type = 'CoT_Semantic_Content_description'
    response = dashscope.MultiModalConversation.call(
        model='qwen-vl-max',
        messages=messages)
    if response.status_code == HTTPStatus.OK:
        model_answer = response.output.choices[0].message.content[0]
    else:
        model_answer = response.code

    qa_data.append({
        'Question': prompt_text,
        'Question Type': question_type,
        'Model Answer': model_answer,
        'Correct Answer': ''
    })
    time.sleep(1)

    image_data['qa_data'] = qa_data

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
    save_file = os.path.join(save_path, f'{model_name}-open_ended-inference_result.pkl')

    all_qa_data = {}
    for image_data in images_QA:
        image_name = image_data['image_property']['image_name']
        inference_result = inference(image_dir, image_data)
        all_qa_data.update({image_name: inference_result})
        print('hello')

    with open(save_file, 'wb') as f:
        pickle.dump(all_qa_data, f)

if __name__ == "__main__":
        main()