from sqlite3 import connect
from random import choices

TAGS = ["신나는","감성적인","달달한","쓸쓸한","청량한","봄","여름","가을","겨울","아침","오후","저녁",
        "밤/새벽","화창한날","비/흐림","크리스마스","눈오는날","맑게갠날","쌀쌀한날","더위","드라이브",
        "운동","등교/출근","하교/퇴근","휴식","파티","산책/여행","독서","공부","사랑/기쁨","이별/슬픔",
        "스트레스","우울함","지침","불안","그리움","외로움","싱숭생숭","설렘","기분전환","팝송","국내 인디",
        "일렉트로닉팝","알앤비","힙합","락","EDM","OST","재즈","클래식","연주곡","J-POP","보사노바"]

# GENRE_SQL1 = ",".join([f' COALESCE("{i}".value, 0)' for i in TAGS[40:]])
# GENRE_SQL2 = "".join([f' LEFT JOIN "{i}" ON music.id = "{i}".music_id' for i in TAGS[40:]])

def music_find(id):
    with connect(r"file:C:\Users\sadif\OneDrive\문서\CODE\Python\server\music.db?mode=ro", uri=True) as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT title, artist, link FROM music WHERE id={id};")

        result = cur.fetchall()
        cur.close()
    return result

def keyword_find(keywords):
    keywords = [f'SELECT music_id, value FROM "{TAGS[i]}"' for i in keywords]

    keywords_sql = " UNION ALL ".join(keywords)
#     sql = f'''
# WITH summed (id, value) AS(
#     SELECT music_id, SUM(value) AS total 
#     FROM ({keywords_sql}) AS COMBINED
#     GROUP BY music_id
#     ORDER BY RANDOM() LIMIT 200
# )
# SELECT
# music.id, music.artist, summed.value, {GENRE_SQL1}
# FROM music 
# LEFT JOIN summed ON music.id == summed.id
# {GENRE_SQL2}
# WHERE music.id == summed.id
# ;
# '''    
    sql = f'''
WITH summed (id, value) AS(
    SELECT music_id, SUM(value) AS total 
    FROM ({keywords_sql}) AS COMBINED
    GROUP BY music_id
    ORDER BY RANDOM() LIMIT 200
)
SELECT
music.id, summed.value
FROM music 
LEFT JOIN summed ON music.id == summed.id
WHERE music.id == summed.id
;
'''

    with connect(r"file:C:\Users\sadif\OneDrive\문서\CODE\Python\server\music.db?mode=ro", uri=True) as conn:
        cur = conn.cursor()
        cur.execute(sql)

        result = cur.fetchall()
        cur.close()
    return result


if __name__ == "__main__":
    print(keyword_find([0,1,2]))