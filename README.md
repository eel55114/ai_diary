# 1. 개요
**음악 추천 일기장은 일기를 작성하면 내용과 감정을 분석해서 '오늘의 음악'을 추천해 주는 데스크톱 일기장 애플리케이션입니다.**
- **기간**: 2024.03.~2024.06. (13주)
- **인원**: 1인
- **담당 역할**: 기획, 디자인, 데스크톱 앱, 백엔드
- **개발 환경**:
    - 데스크톱 앱: Python, Qt6(PySide6), PyInstaller
    - API 서버: Python, Flask, SQLite
    - 외부 API: 기상청 지상 기상자료 API, OpenAI API(GPT-4o, GPT-3.5-Turbo), YouTube Iframe API

# 2. 배경
### 2-1. 기획 의도
- 단순히 텍스트를 작성하는 것을 넘어, AI 감정 분석을 통해 일기에 꼭 맞는 '오늘의 음악'을 결부시켜 감정을 극대화하고 일기 작성의 동기를 부여하고자 했습니다.
- 일기는 민감한 사생활을 담고 있으므로 웹 서비스나 클라우드 저장보다 사용자의 로컬 파일 시스템을 활용하는 데스크톱 애플리케이션으로 개발했습니다.

### 2-2. 목표
- 사용자 로컬 스토리지에서 일기를 작성, 편집, 열람할 수 있는 Qt 기반 Windows 애플리케이션
- 비용 효율적인 LLM 연쇄 파이프라인을 통해 일기를 분석하고 일기 내용과 어울리는 음악을 추천해 주는 Python Flask 기반 API 서버

# 3. 기능
### 3-1. 편집 페이지
<img width="945" height="610" alt="편집 페이지" src="https://github.com/user-attachments/assets/59314d56-b743-408c-b3e7-af68741ca09c" />

- 자동 날씨 정보 제공
    - 설정한 지역 및 일자 데이터를 기반으로 기상청 지상 기상자료 API와 동기화하여 당시의 날씨 정보를 자동으로 불러옵니다.
- 저장 및 AI 분석 요청
    - '일기 마치기' 버튼을 통해 서버에서 일기를 분석하고 일기와 어울리는 '오늘의 음악' 정보를 메타데이터에 저장합니다.

### 3-2. 열람 페이지
<img width="945" height="610" alt="열람 페이지" src="https://github.com/user-attachments/assets/b3bc57d8-ebcc-4d71-ac27-b2920b18c111" />

- 음원 재생용 임베디드 플레이어
    - 추천받은 '오늘의 음악'을 QWebEngineView 위젯에서 YouTube Iframe API를 통해 표시합니다.
    - 애플리케이션 내 조작 컴포넌트를 webview의 JavaScript와 연동하여 webview에 대한 직접 조작 없이 재생 상태를 제어할 수 있습니다

### 3-3. 설정 페이지
<img width="945" height="610" alt="설정 페이지" src="https://github.com/user-attachments/assets/1f2e1369-4de0-4852-90ae-a94799676ded" />

- 개인화된 설정
    - 지역 정보, 일기 파일 저장 위치, 테마를 변경할 수 있습니다.
- 개인 키 사용
    - 기본 일 3회로 제한된 분석 기능을 사용자가 직접 비용을 부담하는 API key를 사용하면 무제한 분석이 가능하도록 구현했습니다.

### 3-4. 다크 모드
<img width="945" height="610" alt="다크 모드 페이지" src="https://github.com/user-attachments/assets/9102d0d7-302f-40d7-b283-ff913afc70ee" />

- 동적 테마 변경
    - Qt Style Sheets를 통해 테마 스위칭 아키텍처를 설계해 실시간으로 라이트/다크 모드간 전환이 가능합니다.




# 4. 구조

```mermaid
graph LR
    subgraph "클라이언트"
        User([사용자])
        App["데스크톱 앱 (PySide6)"]
        File["일기 파일 (.aid / .aic)"]
    end

    subgraph "백엔드 서버"
        Server["API 서버 (Flask)"]
        DB[("음악 DB (SQLite)")]
    end

    subgraph "외부 API"
        OpenAI["OpenAI API"]
        Weather["기상청 날씨 API"]
    end

    %% 1단계: 날씨 연동
    Weather -->|"날씨 데이터 반환"| App
    User -->|"1. 일기 작성"| App

    %% 2단계: 키워드 추출 (1차 요청)
    App -->|"2. 일기 본문 송신\n(POST)"| Server
    Server -->|"3. 1차 축약 및 2차 추출 요청"| OpenAI
    OpenAI -->|"4. 유효 키워드 인덱스 반환"| Server
    Server -->|"5. 키워드 목록 반환\n(Response)"| App
    App -->|"6. 메타데이터 저장"| File

    %% 3단계: 음악 매칭 (2차 요청)
    App -->|"7. 키워드 기반 음악 요청\n(POST)"| Server
    Server <-->|"8. 가중치 기반 복합 쿼리 수행"| DB
    Server -->|"9. 최종 음악 정보 반환"| App
    App -->|"10. 유튜브 웹뷰 스트리밍 재생"| User
```
<div align="center">전체 프로젝트 동작 흐름</div><br/>

### 4-1. AI 일기 분석 파이프라인
LLM의 실시간 추천 방식이 가진 한계(학습 데이터 컷오프, 유명 곡 편중 현상)를 극복하기 위해 LLM을 통해 키워드를 추출 후 로컬 DB에서 음악을 선별하도록 했습니다. 타임아웃 방지와 아키텍처 안정성을 위해 분석 요청을 두 단계의 REST API 호출로 분리했습니다.

1. 키워드 추출: 무상태적으로 사용자의 일기 데이터를 받아 LLM 분석을 통해 키워드를 추출하여 정수형 인덱스 리스트로 클라이언트에 반환합니다.
2. 음악 선별: 클라이언트가 저장한 키워드 인덱스를 서버로 다시 송신하면, 서버는 데이터베이스 연산을 통해 최종 음악을 매칭합니다.
비용이 저렴한 GPT-3.5 Turbo로 원문을 문맥을 유지하며 30% 길이로 축약한 뒤, 지시 이행 능력이 높은 GPT-4o로 최종 키워드(최대 5개)를 추출하는 연쇄 파이프라인을 구축해 단일 모델 사용 대비 최대 42%의 API 비용을 절감했습니다.

### 4-2. 음악 추천 알고리즘과 데이터 구축
- 유튜브, 벅스, 스포티파이의 유저 플레이리스트를 수집하여 일기 도메인에 적합한 40가지 감정/상황/날씨 키워드를 선정하고, 5,600여 개의 음악 데이터와 매칭했습니다. 각 음악이 특정 키워드의 플레이리스트에 얼마나 자주 등장하는지를 천분율 점수로 계량화했습니다.
- 일반 유튜브 검색 시 발생하는 음악 감상에 부적절한 영상(뮤직 비디오, 노래방 버전 등)을 제외하기 위해, YouTube Music의 재생 ID를 추출해 앨범 커버 중심의 공식 음원 정보만 정제하여 수집했습니다.
```mermaid
erDiagram
    music {
        int id PK
        text title "곡명"
        text artist "가수명"
        text link "Youtube 재생 ID"
    }

    신나는 {
        int music_id PK, FK "(music) id"
        int value
    }

    추위 {
        int music_id PK, FK "(music) id"
        int value
    }

    music ||--o| 신나는 : ""
    music ||--o| 추위 : ""
```
- 복합 키워드 요청 시 각 키워드 릴레이션을 JOIN하여 연관성 점수를 합산한 임시 릴레이션을 생성합니다. 이때 추천의 연관성과 다양성을 동시에 제공하기 위해, 음악 선정 확률이 점수 가중치의 제곱에 비례하도록 설계했습니다.

### 4-3. 클라이언트 구현
- PySide6의 QWebEngineView 컴포넌트를 사용하여 소형 웹페이지를 임베디드하고, YouTube Iframe Player API를 자바스크립트 브릿지로 제어하여 애플리케이션과 Webview가 통합적인 경험을 제공하도록 개발했습니다.
- 사용자가 개인 API Key를 등록하면 무제한 분석이 가능합니다. Key 등록 시 비용 부담을 최소화하기 위해, OpenAI 서비스 중 비용이 가장 저렴한 Embedding API를 호출해 결제 유효성을 검증하는 로직을 구현했습니다.
- AI 분석 완료 여부에 따라 파일 확장자를 .aid / .aic로 구분하며, 파일 본문 상단에 YAML 스타일의 메타데이터 헤더를 구성하여 일기 및 음악 정보를 보존합니다.

### 4-4. 보안 최적화
- 클라이언트로부터 수신된 키워드 리스트의 원소가 유효한 정수형인지 파싱 단계에서 검증함으로써, SQL injection 공격을 원천 차단했습니다.
- 서버 API Key 비용 폭증을 막기 위해 Flask-Limiter를 도입하여 24시간 내 호출 횟수를 3회로 제한하고 입력 글자 수를 1,600자로 제한했습니다.


# 5. 문제와 해결
### 5-1. LLM 모델의 지시 이행 능력 한계와 API 이용료 문제
본 프로젝트는 미리 정해진 키워드를 통해 음악을 추천하므로, 제시된 원문과 관련성이 높으면서 유효한 키워드만을 얻을 수 있어야 합니다. 2024년 6월 기준 최신 모델인 GPT-4o 모델은 정해진 키워드를 산출하라는 지시를 정확히 이행할 수 있습니다. GPT-3.5Turbo 모델은 유효한 키워드 2개('쓸쓸한', '여름'), 유효하지 못한 키워드 4개(‘더운’, ‘팔리지 못한’, ‘거지반’, ‘장난군’)을 산출해 지시 수행 능력이 현저하게 떨어지지만, API 이용료가 GPT-4o의 10% 수준으로 저렴합니다.

<img width="1288" height="672" alt="모델 성능 비교" src="https://github.com/user-attachments/assets/eda6ad8f-b645-466f-ad9b-0a0d6f191a3f" /></br>

API 이용료 부담을 해결하기 위해 성능과 이용료가 차이나는 두 모델을 연쇄적으로 분석에 사용했습니다. GPT-3.5Turbo 모델을 통해 원문의 의미와 주요 어휘를 보존하여 30% 길이로 축약하고, GPT-4o 모델이 축약문을 바탕으로 키워드 추출을 수행하게 했습니다. 이러한 축약 단계를 통해 키워드 추출 시 GPT-4o 모델 단독 사용과 유사한 정확성을 얻으면서 API 이용료를 최대 42% 절약할 수 있었습니다. 한글 1,500자 기준 API 이용료는 이하와 같습니다.

<table border="1" align="center">
  <tbody>
    <tr>
      <td rowspan="3" colspan="2" align="center"></td>
      <td colspan="4" align="center">GPT-3.5 Turbo (축약 과정)</td>
      <td colspan="4" align="center">GPT-4o (키워드 추출 과정)</td>
      <td rowspan="3" align="center">비용 합계<br>(원)</td>
    </tr>
    <tr>
      <td colspan="3" align="center">입력</td>
      <td rowspan="2" align="center">출력</td>
      <td colspan="3" align="center">입력</td>
      <td rowspan="2" align="center">출력</td>
    </tr>
    <tr>
      <td align="center">데이터</td>
      <td align="center">프롬프트</td>
      <td align="center">계</td>
      <td align="center">데이터</td>
      <td align="center">프롬프트</td>
      <td align="center">계</td>
    </tr>
    <tr>
      <td rowspan="2" align="center">축약<br>없음</td>
      <td align="center">토큰 수</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">1760</td>
      <td align="center">295</td>
      <td align="center">2055</td>
      <td align="center">30</td>
      <td rowspan="2" align="center">14.59</td>
    </tr>
    <tr>
      <td align="center">비용(원)</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">-</td>
      <td align="center">11.97</td>
      <td align="center">02.01</td>
      <td align="center">13.97</td>
      <td align="center">00.61</td>
    </tr>
    <tr>
      <td rowspan="2" align="center">축약<br>사용</td>
      <td align="center">토큰 수</td>
      <td align="center">1760</td>
      <td align="center">36</td>
      <td align="center">1796</td>
      <td align="center">528</td>
      <td align="center">528</td>
      <td align="center">295</td>
      <td align="center">823</td>
      <td align="center">30</td>
      <td rowspan="2" align="center">08.51</td>
    </tr>
    <tr>
      <td align="center">비용(원)</td>
      <td align="center">01.20</td>
      <td align="center">00.03</td>
      <td align="center">01.22</td>
      <td align="center">01.08</td>
      <td align="center">03.59</td>
      <td align="center">02.01</td>
      <td align="center">05.60</td>
      <td align="center">00.61</td>
    </tr>
  </tbody>
</table>
<div align="center">AI 분석 방식별 예상 토큰 수 및 API 사용료(2024년 6월 기준)</div><br/>
