# 프롬프트 구조

진단에서 "구조가 약하다"고 판단되면 이 문서를 참조한다.

---

## 1. 4요소

프롬프트는 네 가지 요소의 조합이다. 모두 필수는 아니지만, 빠진 요소가 있으면 의도적인지 확인한다.

### Instruction

태스크 지시. 프롬프트의 가장 앞에 배치한다.

- 명확한 동작 동사 사용: Write, Classify, Summarize, Translate, Extract, Compare, Evaluate
- "다음 텍스트를 분석해줘" 같은 모호한 지시 대신 "다음 텍스트에서 감정을 Positive/Negative/Neutral로 분류해" 처럼 구체적으로
- 하나의 프롬프트에 하나의 핵심 지시. 복합 지시가 필요하면 Prompt Chaining 고려

### Context

배경 정보, 제약 조건과 그 이유, 참고 자료.

- Few-shot examples, 검색 결과, 스키마 정보, 도메인 지식 등
- Instruction과 delimiter로 구분 (아래 "구조 분리 패턴" 참조)
- 관련 있는 정보만 포함. 무관한 context는 성능을 떨어뜨린다 (noisy information)

### Input Data

처리 대상 데이터, 사용자 입력.

- System instruction과 구조적으로 분리한다 — prompt injection 방어의 기본
- XML 태그(`<user_query>`, `<document>` 등)로 영역을 명확히 격리
- 데이터가 길면 핵심 부분만 발췌하거나 요약을 먼저 제공
- 동적 context(현재 날짜/시간, 사용자 locale 등)는 template 변수로 주입한다 — 빠지면 모델이 추측한다

### Output Indicator

기대 출력 형식을 명시적으로 유도한다.

- API 환경에서 파싱 가능한 JSON이 필요하면 prefill·정규식 재시도보다 **structured outputs(JSON Schema)**을 우선한다
- 포맷형: "마크다운 테이블로 정리해", "필드별 타입/예시값 명시"
- 스키마/XML 구조가 필요할 때만 형식을 고정하고, 자유 서술에는 불필요한 템플릿을 씌우지 않는다

## 2. 구조 분리 패턴

프롬프트 내 영역을 시각적으로 분리해야 모델이 각 부분의 역할을 정확히 인식한다.

### Delimiter 종류와 용도

| Delimiter | 용도 | 예시 |
|-----------|------|------|
| `###` | Instruction과 Context 분리 | `### Context:` |
| `---` | 섹션 간 구분 | Instruction --- Examples --- Input |
| `"""` | 인용/데이터 블록 감싸기 | `"""스키마 정보"""` |
| `<tag></tag>` | User input 격리, 구조화된 영역 | `<user_query>...</user_query>` |
| `//` | 경량 inline 구분 (few-shot) | `텍스트 // 라벨` |

### 배치 원칙

- Instruction과 목표·완료 기준을 프롬프트 **앞부분**에 배치
- User input은 XML 태그로 격리하여 system instruction과 경계를 명확히
- 캐시 효율을 위해 정적 지시·컨텍스트를 앞에, 동적 입력을 뒤에 둔다

## 3. Role 구조

Chat 모델에서 system/user/assistant 역할을 활용하는 패턴.

- **system**: behavior(의도)와 identity(톤/스타일)를 분리하여 설정. "You are a technical writer who explains complex topics clearly."
- **user**: 실제 input과 question
- **assistant**: few-shot에서 기대 응답 형식을 시연. 첫 번째 assistant 메시지로 출력 톤을 고정할 수 있다

모델에 따라 system message보다 user message에 instruction을 넣는 게 더 효과적일 수 있다. 대상 모델의 특성 고려.

## 4. 작성 원칙

### 긍정형 지시

"~하지 마" 대신 "~해" + 대안 행동/fallback 응답을 명시한다.

- Bad: "전문 용어를 사용하지 마"
- Good: "일상 언어로 설명해. 전문 용어가 필요하면 괄호 안에 풀어서 적어"
- Fallback 패턴: "확실하지 않으면 'Unsure about answer'라고 답해"

### 구체성 (수치 캡 대신 목적·완료 기준)

모호한 지시는 임의의 글자/문장 수 제한 대신 독자, 용도, 완료 기준으로 구체화한다. 실제 UI·프로토콜 제한이 없는 수치 캡("2-3문장으로")은 복잡한 답의 품질을 깎는다.

- "짧게" → "핵심 결론과 다음 행동만 훑어볼 수 있게"
- "쉽게" → "비전공 독자가 용어 설명 없이 이해할 수 있게"
- "자세하게" → "원인, 영향 범위, 해결 방안을 각각 포함해"

### 이유와 평이한 어조

핵심 제약을 반복하거나 대문자(`MUST`, `CRITICAL`)로 강조하지 않는다. 현재 프론티어 모델은 평이한 문장에도 강하게 반응하며, 강조 남발은 과잉 적용과 불필요한 비용을 부른다. 제약이 왜 필요한지 한 번 명확히 적는다.

### Noise 제거

관련 없는 디테일, 중복 설명, 순서가 무관한 단계 지시를 제거한다. 정보가 많을수록 좋은 게 아니다 — 관련성과 실제 판단 근거가 핵심.

## 5. 재사용 패턴

### Template 변수

반복 사용하는 프롬프트는 `{variable}` placeholder로 템플릿화한다.

```
다음 {language} 코드를 리뷰해. {focus_area}에 집중해서 {output_format}으로 정리해.
```

### Prompt Function

프롬프트를 함수처럼 캡슐화하면 여러 프롬프트를 chain하여 workflow를 구성할 수 있다.

구조: **Name** (함수명) + **Input** (입력 정의) + **Rules** (처리 규칙) + **Output** (출력 형식)
