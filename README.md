# BSC Strategy Editor

AI 기반 Balanced Scorecard 전략 관리 시스템

![Vue](https://img.shields.io/badge/Vue-3.x-4FC08D?logo=vue.js)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi)
![Neo4j](https://img.shields.io/badge/Neo4j-5.x-008CC1?logo=neo4j)
![LangChain](https://img.shields.io/badge/LangChain-0.1-1C3C3C)

## 📋 개요

BSC Strategy Editor는 VueFlow 기반 전략 맵 편집기와 이니셔티브 타임라인을 결합한 AI 기반 전략 관리 도구입니다.

### 핵심 기능

- **📊 전략 맵 편집기**: VueFlow 기반의 드래그 앤 드롭 전략 노드 편집
- **📅 이니셔티브 타임라인**: 간트 차트 / 마일스톤 뷰 지원
- **🤖 AI 자동 추출**: 문서에서 전략, KPI, 이니셔티브 자동 추출
- **🔗 Neo4j 그래프 DB**: 전략 간 관계 및 인과관계 저장

### BSC 관점

- 💰 **재무 (Financial)**: 수익성, 성장성 관련 전략
- 👥 **고객 (Customer)**: 고객 만족, 시장 점유율 전략
- ⚙️ **내부프로세스 (Internal)**: 운영 효율성, 품질 전략
- 📚 **학습과 성장 (Learning)**: 인재 개발, 혁신 전략

## 🚀 시작하기

### 사전 요구사항

- Python 3.10+
- Node.js 18+
- Neo4j 5.x (Docker 권장)

### Neo4j 실행 (Docker)

```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:5
```

### Backend 설정

```bash
cd backend

# 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일에서 Neo4j 및 OpenAI 설정 수정

# 서버 실행
uvicorn app.main:app --reload --port 8000
```

### Frontend 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

### 접속

- Frontend: http://localhost:5173
- Backend API Docs: http://localhost:8000/docs
- Neo4j Browser: http://localhost:7474

## 📁 프로젝트 구조

```
strategy_ai/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI 앱
│   │   ├── config.py         # 설정
│   │   ├── database.py       # Neo4j 연결
│   │   ├── models.py         # Pydantic 모델
│   │   ├── routers/
│   │   │   ├── strategies.py # 전략 CRUD API
│   │   │   └── documents.py  # 문서/AI API
│   │   └── services/
│   │       ├── strategy_service.py  # 전략 비즈니스 로직
│   │       └── ai_service.py        # AI 추출 로직
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── style.css
│   │   ├── stores/
│   │   │   └── strategy.js   # Pinia 스토어
│   │   └── components/
│   │       ├── TopBar.vue
│   │       ├── StrategyMap.vue
│   │       ├── StrategyNode.vue
│   │       ├── InitiativeTimeline.vue
│   │       └── DocumentUpload.vue
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
└── PRD.md
```

## 🔌 API 엔드포인트

### 전략 (Strategies)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/strategies/` | 모든 전략 조회 |
| GET | `/api/strategies/graph` | VueFlow용 그래프 데이터 |
| POST | `/api/strategies/` | 전략 생성 |
| PATCH | `/api/strategies/{id}` | 전략 수정 |
| DELETE | `/api/strategies/{id}` | 전략 삭제 |
| POST | `/api/strategies/relations` | 전략 관계 생성 |

### KPI

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/strategies/{id}/kpis` | 전략별 KPI 조회 |
| POST | `/api/strategies/{id}/kpis` | KPI 생성 |
| PATCH | `/api/strategies/kpis/{id}` | KPI 수정 |

### 이니셔티브 (Initiatives)

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/strategies/initiatives/all` | 모든 이니셔티브 |
| GET | `/api/strategies/{id}/initiatives` | 전략별 이니셔티브 |
| POST | `/api/strategies/{id}/initiatives` | 이니셔티브 생성 |
| PATCH | `/api/strategies/initiatives/{id}` | 이니셔티브 수정 |

### AI / 문서

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/documents/upload` | 문서 업로드 |
| POST | `/api/documents/extract/preview` | AI 추출 미리보기 |
| POST | `/api/documents/apply/{id}` | 추출 결과 적용 |
| POST | `/api/documents/generate-initiatives/{id}` | AI 이니셔티브 생성 |

## 🎨 기술 스택

### Frontend
- **Vue 3** - Composition API
- **VueFlow** - 그래프 에디터
- **Pinia** - 상태 관리
- **Tailwind CSS** - 스타일링
- **GSAP** - 애니메이션

### Backend
- **FastAPI** - REST API
- **Neo4j** - 그래프 데이터베이스
- **LangChain** - AI/LLM 통합
- **Pydantic** - 데이터 검증

## 📊 Neo4j 데이터 모델

### 노드

```cypher
(:Strategy {id, name, perspective, description, position_x, position_y})
(:KPI {id, name, target_value, current_value, unit})
(:Initiative {id, name, start_date, end_date, status, owner})
(:Milestone {id, name, due_date})
(:Document {id, title, doc_type})
```

### 관계

```cypher
(:Strategy)-[:HAS_KPI]->(:KPI)
(:Strategy)-[:EXECUTED_BY]->(:Initiative)
(:Strategy)-[:CAUSES|SUPPORTS|CHILD_OF]->(:Strategy)
(:Initiative)-[:HAS_MILESTONE]->(:Milestone)
(:Document)-[:SOURCE_OF]->(:Strategy)
```

## 🔧 환경 변수

```env
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# OpenAI (AI 기능 사용 시)
OPENAI_API_KEY=your_openai_key

# App
APP_ENV=development
DEBUG=true
```

## 📝 라이센스

MIT License

