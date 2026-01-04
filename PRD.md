

# PRD: BSC Strategy Editor (Agent-Assisted)

## 1. 제품 개요 (Overview)

**BSC Strategy Editor**는

* **VueFlow 기반 전략 맵 편집기(좌측)** 와
* **전략별 이니셔티브를 간트차트/마일스톤 형태로 시각화하는 패널(우측)** 을 결합한
  **AI 기반 전략 관리 및 실행 추적 도구**이다.

이 도구는 기존의 문서(PDF, 노트, 전략 보고서)를 입력하면
**LangGraph 기반 Agent가 전략·KPI·이니셔티브를 자동 추출하여 Neo4j에 전략 구조를 구성**한다.

---

## 2. 핵심 사용자 (Personas)

| Persona  | 설명                                |
| -------- | --------------------------------- |
| CEO / 임원 | 전략 간 인과관계와 KPI 달성 현황을 직관적으로 보고 싶음 |
| 전략기획팀    | 전략을 구조화하고 실행 이니셔티브를 관리            |
| PMO      | 전략 실행 일정과 진척을 간트/마일스톤으로 관리        |
| 컨설턴트     | 기존 고객 전략 문서를 빠르게 구조화              |

---

## 3. 핵심 UX 구성

### 3.1 전체 화면 레이아웃

```
+----------------------------------------------------+
|  [Perspective Filter: 재무 | 고객 | 내부 | 학습 ]  |
+----------------------+-----------------------------+
|                      |                             |
|  VueFlow Strategy    |  Initiative Timeline        |
|  Map (좌측)          |  (우측)                      |
|                      |  - Gantt View               |
|  - Strategy Nodes    |  - Milestone View           |
|  - KPI Gauge         |  - Drag & Resize            |
|  - Drag & Drop       |                             |
|                      |                             |
+----------------------+-----------------------------+
```

---

### 3.2 좌측: VueFlow 기반 전략 맵

#### 전략 노드 UI

* 색상: **화이트 + 라이트 스카이블루**
* 구성:

  * 전략명
  * KPI 게이지 (원형 or 바)
  * KPI 현재값 / 목표값
* Hover 시:

  * KPI 상세
  * 연결된 이니셔티브 수

#### 전략 그룹

* BSC 관점별 그룹

  * 재무(Financial)
  * 고객(Customer)
  * 내부프로세스(Internal)
  * 학습과 성장(Learning)

---

### 3.3 전략 Drag & Drop 규칙

| 액션                         | 결과                  |
| -------------------------- | ------------------- |
| 전략 노드의 꼬리를 드래그 → 다른 전략에 드롭 | **하위 전략 생성**        |
| 전략 노드 → 관점 그룹으로 드롭         | 해당 관점으로 이동          |
| 전략 삭제                      | 하위 전략 cascade 옵션 제공 |

> 전략 간 관계는 **CAUSES / SUPPORTS** 타입으로 저장 가능

---

### 3.4 우측: Initiative Timeline

#### View Mode

* **Gantt Chart**
* **Milestone Timeline**

#### Initiative 구성

* Initiative 명
* 기간 (Start / End)
* 담당자
* 상태 (Planned / In Progress / Done)
* 연결된 KPI

#### 동작

* 전략 노드 선택 → 연결된 이니셔티브 자동 필터링
* Drag로 일정 변경 → Neo4j 반영

---

## 4. AI 기반 전략 자동 구성 (LangGraph Agent)

### 4.1 입력 소스

* PDF
* Markdown / Text Note
* 전략 보고서 (BSC, OKR, 중장기 계획)

---

### 4.2 Agent 역할 분해 (LangGraph)

```mermaid
graph TD
    A[Document Ingest] --> B[Page Splitter]
    B --> C[Strategy Extractor]
    C --> D[KPI Extractor]
    D --> E[Initiative Extractor]
    E --> F[Relationship Analyzer]
    F --> G[Neo4j Writer]
```

---

### 4.3 Agent 기능 상세

#### Strategy Extractor

* 문단에서 전략 문장 탐지
* 관점 분류 (재무/고객/내부/학습)
* 상위/하위 전략 암시 분석

#### KPI Extractor

* 수치 + 목표 표현 인식
* KPI 이름, 단위, 목표값 추출

#### Initiative Extractor

* “~을 통해”, “~을 실행하여” 구문 분석
* 일정 단서 인식 (분기, 연도)

#### Relationship Analyzer

* 인과 관계 키워드:

  * “이를 통해”
  * “결과적으로”
  * “기반이 되는”

---

## 5. Neo4j 데이터 모델 설계

### 5.1 노드 타입

#### Strategy

```cypher
(:Strategy {
  id,
  name,
  perspective,        // Financial | Customer | Internal | Learning
  description,
  createdAt
})
```

#### KPI

```cypher
(:KPI {
  id,
  name,
  targetValue,
  currentValue,
  unit
})
```

#### Initiative

```cypher
(:Initiative {
  id,
  name,
  startDate,
  endDate,
  status,
  owner
})
```

#### Document

```cypher
(:Document {
  id,
  type,       // pdf, note
  title,
  uploadedAt
})
```

---

### 5.2 관계 타입

```cypher
(:Strategy)-[:HAS_KPI]->(:KPI)
(:Strategy)-[:EXECUTED_BY]->(:Initiative)
(:Strategy)-[:CHILD_OF]->(:Strategy)
(:Strategy)-[:CAUSES]->(:Strategy)
(:Document)-[:SOURCE_OF]->(:Strategy)
(:Document)-[:SOURCE_OF]->(:KPI)
```

---

### 5.3 예시 구조

```cypher
(FinancialStrategy)-[:CAUSES]->(CustomerStrategy)
(CustomerStrategy)-[:CAUSES]->(InternalStrategy)
```

---

## 6. 핵심 기능 요구사항 (Functional Requirements)

### 전략 편집

* [ ] 전략 노드 CRUD
* [ ] Drag & Drop 계층 변경
* [ ] KPI 실시간 게이지 반영

### Initiative 관리

* [ ] 간트/마일스톤 뷰 전환
* [ ] 일정 변경 시 즉시 저장

### AI 자동 구성

* [ ] 문서 업로드
* [ ] 추출 결과 미리보기
* [ ] 사용자 승인 후 반영

---

## 7. 비기능 요구사항 (Non-Functional)

| 항목        | 요구                 |
| --------- | ------------------ |
| 그래프 성능    | 10k 전략 노드 이상 대응    |
| Undo/Redo | 전략 편집 히스토리         |
| 확장성       | OKR / ESG 전략 확장 가능 |
| 보안        | 전략 단위 접근 제어        |

---

## 8. 기술 스택 제안

| 영역           | 기술                         |
| ------------ | -------------------------- |
| Frontend     | Vue3 + VueFlow             |
| Timeline     | vis-timeline or custom SVG |
| Backend      | FastAPI / Node             |
| Graph DB     | Neo4j                      |
| AI           | LangChain + LangGraph      |
| File Parsing | pdfplumber / unstructured  |

---

## 9. 확장 아이디어 (Next)

* 전략 KPI → 실제 시스템 데이터 연동
* 전략 시뮬레이션 (KPI 변화 예측)
* BSC ↔ OKR 자동 변환
* 전략 실행 성과 BSC 대시보드 자동 생성


---

# PRD 확장: AI Strategy Initiative & Milestone Orchestration

## 1. 문제 정의 (Why this matters)

현재 많은 조직에서 발생하는 단절:

* 전략은 있지만 **이니셔티브가 사람 손으로 감에 의존**
* 이니셔티브 간 **선후·의존관계가 불명확**
* 프로젝트(PMS)는 각자 놀고 있음
  → 전략과 느슨한 “참조 관계”일 뿐 **강제력 없음**
* 책임자는 직급/연차 기준으로 정해져 **실제 적합성 미반영**

### 목표

> **AI가 전략을 읽고 → 실행 가능한 이니셔티브 묶음을 만들고 →
> 마일스톤·의존성·책임자를 설정 →
> 모든 프로젝트를 이 마일스톤에 “강제 정렬”**

---

## 2. 핵심 개념 요약

### 한 문장으로

> **전략 → (AI) 이니셔티브 그래프 → 마일스톤 → PMS 프로젝트 강제 연결**

---

## 3. 전체 구조 개요

```
[BSC Strategy]
   ↓ (AI Decomposition)
[Initiative Set]
   ↓
[Milestones + Dependencies]
   ↓
[Responsible Owner Selection]
   ↓
[PMS Project Binding]
   ↓
[Execution & Feedback → KPI]
```

---

## 4. AI 기반 이니셔티브 자동 수립

### 4.1 입력 정보

AI가 참조하는 컨텍스트

* 전략 노드

  * 목표 KPI
  * 현재 KPI 상태
* 연결된 프로세스
* 과거 유사 전략/이니셔티브
* 조직도 + 역할 정의
* 가용 PMS 프로젝트 유형 템플릿

---

### 4.2 AI 역할 분해 (LangGraph)

```mermaid
graph TD
    A[Strategy Context] --> B[Initiative Generator]
    B --> C[Milestone Planner]
    C --> D[Dependency Resolver]
    D --> E[Owner Selector]
    E --> F[Validation & Proposal]
```

---

### 4.3 Initiative Generator

AI는 전략을 **실행 언어**로 변환한다.

#### 예시

전략:

> “고객 응답 속도 개선”

AI 생성 이니셔티브:

1. 고객 요청 접수 프로세스 단순화
2. 병목 Task 자동화
3. SLA 모니터링 체계 구축
4. 고객 응대 교육 강화

---

## 5. 마일스톤 자동 설정

### 5.1 마일스톤 생성 규칙

각 이니셔티브는 최소 다음을 가진다.

* Start Milestone
* Validation Milestone
* Outcome Milestone

#### 예시

| Initiative | Milestones               |
| ---------- | ------------------------ |
| 프로세스 단순화   | As-Is 분석 → To-Be 설계 → 적용 |
| 자동화        | 대상 선정 → 개발 → 적용          |
| 모니터링       | 지표 정의 → 대시보드 구축          |

---

### 5.2 Dependency 자동 수립

AI는 다음 기준으로 의존성을 설정한다.

* **선행 조건**

  * 데이터 정의가 먼저인가?
  * 조직 합의가 필요한가?
* **논리적 흐름**

  * 설계 → 구현 → 운영
* **과거 성공 패턴**

#### Dependency 예시

```
[프로세스 단순화]
        ↓
[자동화]
        ↓
[모니터링]
```

---

## 6. 조직도 기반 책임자 자동 선정

### 6.1 조직도 모델 (개념)

```text
Employee
 ├─ Role
 ├─ Capability Tags
 ├─ Past Initiative Performance
 ├─ Current Load
```

---

### 6.2 책임자 선정 기준 (AI Scoring)

| 기준     | 설명               |
| ------ | ---------------- |
| 역할 적합성 | 해당 전략/프로세스 책임 범위 |
| 도메인 경험 | 유사 이니셔티브 수행 이력   |
| KPI 성과 | 과거 KPI 개선 기여     |
| 가용성    | 현재 진행 중 프로젝트 수   |

> **직급은 참고 정보일 뿐, 결정 요인이 아님**

---

### 6.3 UX

* AI 추천 책임자 리스트
* 추천 사유 자연어 설명
* 관리자가 변경 가능 (Override)

---

## 7. PMS(Project Management System) 강제 연계

### 7.1 핵심 원칙

> **프로젝트는 자유롭지만,
> 마일스톤에는 반드시 정렬되어야 한다**

---

### 7.2 PMS 연계 방식

#### Initiative ↔ Project 관계

```text
Initiative Milestone
   ↑
(Project Phase / Epic)
```

* 각 프로젝트는:

  * 반드시 하나 이상의 Initiative Milestone에 연결
  * 연결되지 않으면 “전략 비정렬” 상태로 표시

---

### 7.3 강제 규칙 (Hard Constraints)

* 프로젝트 시작 조건:

  * 연결된 마일스톤이 Active 상태
* 프로젝트 완료 조건:

  * 마일스톤 Validation 통과
* 일정 변경:

  * 마일스톤 영향도 시뮬레이션 표시

---

## 8. 사용자 경험 설계

### 8.1 전략 관리자 UX

* 전략 클릭 →

  * AI 제안 이니셔티브 그래프 표시
* Drag로 이니셔티브 병합/삭제
* “적용” 시:

  * 조직/프로젝트에 자동 반영

---

### 8.2 프로젝트 관리자 UX

* PMS에서 프로젝트 생성 시:

  * “연결할 전략/이니셔티브 선택” 필수
* 연결된 마일스톤이 타임라인에 표시
* 전략 KPI 영향도 미리보기

---

### 8.3 직원 개인 UX

* “내가 책임자인 이니셔티브”
* 연결된 프로젝트 진행률
* 전략 KPI에 미치는 영향도

---

## 9. Neo4j 확장 모델

### 주요 노드

```cypher
(:Initiative {id, name, status})
(:Milestone {id, name, dueDate})
(:Project {id, name, pmsType})
(:Employee {id, role})
```

### 주요 관계

```cypher
(:Strategy)-[:HAS_INITIATIVE]->(:Initiative)
(:Initiative)-[:HAS_MILESTONE]->(:Milestone)
(:Milestone)-[:DEPENDS_ON]->(:Milestone)
(:Initiative)-[:OWNED_BY]->(:Employee)
(:Project)-[:ALIGNED_TO]->(:Milestone)
```

---

## 10. 이 설계의 본질적 차별점

### 기존 시스템

* 전략 ↔ 프로젝트: 참고 관계
* PMS는 독립 왕국

### 이 설계

* **전략이 프로젝트 구조를 결정**
* **마일스톤이 조직 실행을 강제**
* AI가 “경영-조직-실행”을 중재

---

## 11. 한 줄 요약

> **AI가 전략을 실행 가능한 ‘이니셔티브 그래프’로 바꾸고,
> 조직과 모든 프로젝트를 그 그래프에 강제로 정렬시키는 시스템**

---

# PRD: Process-Linked BSC Strategy & Contribution System

## 1. 문제 정의 (Why)

기존 BSC 시스템의 한계는 다음과 같다.

* 전략(KPI)이 **실제 업무 프로세스와 단절**
* KPI 수치는 있지만 **누가 어떻게 기여했는지 불투명**
* 직원·팀 입장에서는
  → “내 일이 회사 전략에 무슨 의미가 있지?”가 보이지 않음

### 이 PRD의 목표

> **프로세스 실행 → KPI 자동 수집 → 개인/팀 기여도 계산 → 전략맵 시각화**
> 를 하나의 연속된 경험으로 연결한다.

---

## 2. 핵심 설계 원칙 (Design Principles)

1. **KPI는 “보고용 지표”가 아니라 “프로세스 결과”에서 자동 발생**
2. 전략은 추상 개념이 아니라 **실제 프로세스 성과의 집합**
3. 개인은 전략을 “보는 사람”이 아니라 **기여하는 주체**
4. 모든 뷰는
   **회사 → 전략 → KPI → 프로세스 → 개인**
   으로 자연스럽게 Drill-down / Roll-up 가능해야 한다

---

## 3. 전체 개념 아키텍처

```
[업무 프로세스 실행]
   ↓
[자동 KPI 수집]
   - Cycle Time
   - Rework Rate
   - Satisfaction Survey
   ↓
[기여도 계산 Engine]
   - 개인
   - 팀
   ↓
[KPI Aggregation]
   ↓
[BSC 전략맵 반영]
   ↓
[개인/팀 전략 대시보드]
```

---

## 4. KPI 수집 설계 (Process-Driven KPI)

### 4.1 KPI 유형

| KPI 유형                | 수집 방식                 |
| --------------------- | --------------------- |
| Cycle Time            | 프로세스 인스턴스 시작~종료 자동 측정 |
| Rework Rate           | 동일 프로세스 재진입/되돌림 이벤트   |
| Outcome Quality       | 프로세스 종료 시 자동 설문       |
| Customer Satisfaction | 외부 고객 설문 (링크/이메일)     |
| Internal Satisfaction | 내부 다음 단계 담당자 설문       |

---

### 4.2 설문 자동화 UX (중요)

#### 프로세스 모델에 포함됨

```
[업무 완료]
   ↓
[자동 설문 Task 생성]
   - 내부/외부 구분
   - 1~3문항
   - 모바일 친화
```

✔ 사용자는 “설문을 한다”는 인식 없이
**프로세스 일부로 자연스럽게 응답**

---

## 5. KPI ↔ 전략 연결 모델

### 핵심 개념

> **전략은 직접 KPI를 “생성”하지 않는다**
> **전략은 여러 KPI를 “해석”한다**

---

### 5.1 연결 구조

```
[Process KPI]
   ↓ (aggregation rule)
[Strategic KPI]
   ↓
[BSC Strategy Node]
```

#### 예시

* 프로세스 KPI

  * 평균 처리시간
  * 재작업률
  * 만족도 점수

→ 전략 KPI

> “고객 응답 속도 개선 지수”

→ 연결된 전략

> “고객 만족도 향상”

---

### 5.2 전략 노드에서의 KPI 표현 (UX)

* KPI 게이지는 **실시간 집계값**
* Hover 시:

  * 어떤 프로세스 KPI가 기여 중인지
  * 가중치 비율
  * 개인/팀 기여 Top N

---

## 6. 개인·팀 기여도 계산 모델

### 6.1 기본 원칙

1. **기여도는 ‘성과 점수’가 아니라 ‘영향도’**
2. 모든 KPI는 **여러 사람의 기여 합**
3. 기여도는 **가중치 규칙으로 계산**

---

### 6.2 기여도 계산 예시

#### Cycle Time KPI

| 기여 요소         | 가중치 |
| ------------- | --- |
| 담당 Task 수행 시간 | 50% |
| 재작업 발생 여부     | 30% |
| 지연 발생 여부      | 20% |

→ 개인별 기여 점수 산출

---

#### Satisfaction KPI

| 요소       | 가중치 |
| -------- | --- |
| 담당자      | 60% |
| 승인자      | 20% |
| 프로세스 설계팀 | 20% |

---

## 7. 개인 전략 대시보드 UX

### 7.1 기본 화면 구성

```
[내가 기여한 전략들]
  - 전략 카드 + 기여도 %
  - 내 순위 / 팀 평균

[이번 달 KPI 기여]
  - Cycle Time ↓
  - Satisfaction ↑

[내 업무 → 회사 전략 연결]
  Task → Process → KPI → Strategy
```

---

### 7.2 필터링 경험 (중요)

* 보기 옵션:

  * 👤 나
  * 👥 내 팀
  * 🏢 전체

* 동일한 BSC 전략맵이
  → **필터에 따라 색상/강도만 달라짐**

> “같은 전략맵, 다른 관점”

---

## 8. BSC 전략맵에서의 확장 UX

### 8.1 전략 노드 시각적 의미

| 상태        | 표현        |
| --------- | --------- |
| KPI 목표 달성 | 밝은 하늘색    |
| 정체        | 연한 흰색     |
| 위험        | 연한 붉은 테두리 |

### 8.2 개인 필터 ON 시

* 전략 노드 내부에:

  * “내 기여도: 12%”
  * 팀 평균 대비 +/-

---

## 9. Neo4j 확장 데이터 모델

### 주요 추가 노드

```cypher
(:ProcessInstance {id, startTime, endTime})
(:TaskInstance {id, duration, ownerId})
(:SurveyResponse {score, type})
(:Contribution {value, weight})
```

### 주요 관계

```cypher
(:ProcessInstance)-[:GENERATES]->(:KPI)
(:TaskInstance)-[:CONTRIBUTES_TO]->(:KPI)
(:Employee)-[:HAS_CONTRIBUTION]->(:Contribution)
(:Contribution)-[:IMPACTS]->(:KPI)
(:KPI)-[:AGGREGATED_TO]->(:Strategy)
```

---

## 10. 사용자 경험의 핵심 메시지

### 임원에게

> “이 전략은 실제로 이런 프로세스에서, 이런 사람들에 의해 만들어집니다.”

### 직원에게

> “내가 오늘 한 이 업무는 회사 전략의 이 부분을 움직였습니다.”

---

## 11. 확장 방향 (Roadmap)

* 전략 KPI → 보상/평가 연계
* 전략 시뮬레이션 (특정 팀 인력 증가 시 KPI 변화)
* AI 전략 코치:

  * “이 KPI를 올리려면 어떤 프로세스를 개선해야 할까요?”

---

## 한 줄 요약

> **BSC 전략맵을 ‘경영 그림’에서
> ‘모든 직원의 일상 업무가 연결된 살아있는 지도’로 바꾸는 설계**


---

