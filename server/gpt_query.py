import os
import openai

PRESET_KEY = os.getenv("OPENAI_PRESET_KEY")

TAGS = ["신나는","감성적인","달달한","쓸쓸한","청량한","봄","여름","가을","겨울","아침","오후","저녁",
        "밤/새벽","화창한날","비/흐림","크리스마스","눈오는날","맑게갠날","쌀쌀한날","더위","드라이브",
        "운동","등교/출근","하교/퇴근","휴식","파티","산책/여행","독서","공부","사랑/기쁨","이별/슬픔",
        "스트레스","우울함","지침","불안","그리움","외로움","싱숭생숭","설렘","기분전환"]

def summary(user_text, user_key=None):
    if user_key:
        api_key = user_key
    else:
        api_key = PRESET_KEY

    client = openai.OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-3.5-turbo-0125",
        messages=[
            {
                "role": "system",
                "content": [
                    {
                    "type": "text",
                    "text": r"A block of text is provided. Shrink the text to 30% of its original length by using its original language."
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                    "type": "text",
                    "text": user_text
                    }
                ]
            }
        ],
        temperature=0.5,
        max_tokens= 1100,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
        )
    
    return response.choices[0].message.content

def is_valid(user_key):
    try:
        client = openai.OpenAI(api_key=user_key)
        response = client.embeddings.create(
            input="a",
            model="text-embedding-3-small"
        )
        return True
    except:
        return False

def keyword_query(user_text, user_key=None):
    if user_key:
        api_key = user_key
    else:
        api_key = PRESET_KEY

    client = openai.OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
            "role": "system",
            "content": [
                {
                "type": "text",
                "text": r'''Text block will provided. You must respond keywords match the text.
The response must follow three rules.
1)set of comma-separated keywords.
2)subset of the 'keyword list'.
3)set of at most under 6 keywords.
The keyword list(Each keyword is separated by comma): 신나는,감성적인,달달한,쓸쓸한,청량한,봄,여름,가을,겨울,아침,오후,저녁,밤/새벽,화창한날,비/흐림,크리스마스,눈오는날,맑게갠날,쌀쌀한날,더위,드라이브,운동,등교/출근,하교/퇴근,휴식,파티,산책/여행,독서,공부,사랑/기쁨,이별/슬픔,스트레스,우울함,지침,불안,그리움,외로움,싱숭생숭,설렘,기분전환'''
                }
            ]
            },
            {
            "role": "user",
            "content": [
                {
                "type": "text",
                "text": user_text
                }
            ]
            }
        ],
        temperature=0.9,
        max_tokens= 50,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
        )
    
    return response.choices[0].message.content

def extract_keyword(uset_text):
    result = []
    count = 0
    
    while count < 2:
        content = keyword_query(uset_text)
        content = [i.strip() for i in content.split(",")]

        for keyword in content:
            if keyword in TAGS:
                result.append(keyword)
            else:
                continue
        
        if result:
            break
        else:
            count += 1

    return [TAGS.index(i) for i in result]

# if __name__ == "__main__" :
#     print(is_valid("1"))