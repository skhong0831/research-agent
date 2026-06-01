# 2026-06-01 Agentic AI Daily Report

## 수집 통계
- 전체 후보: 4건 (YouTube 1건 + arXiv 3건)
- 최종 선별: 3건

## 오늘의 주요 연구

| 제목 / 출처 | 핵심 기여 | 핵심 방법론 | 성능 수치 | 적용 가능성 | 중요도 |
|---|---|---|---|---|---|
| [AgentGL: Towards Agentic Graph Learning with LLMs via Reinforcement Learning](https://arxiv.org/abs/2604.05846) | 그래프 학습을 단순 임베딩이 아닌 에이전트 기반 topology-aware 탐색 + LLM 추론의 반복 과정(AGL)으로 재정의. 기존 GraphLLM·GraphRAG 패러다임과 명확히 구분되는 새로운 접근 제시. | RL 기반 AgentGL 프레임워크: 그래프 전용 navigation tool(멀티스케일 탐색) + search-constrained thinking + graph-conditioned curriculum RL(단계별 지도 없이 장기 정책 학습). | 노드 분류 최대 +17.5%p, 링크 예측 최대 +28.4%p (GraphLLM·GraphRAG baseline 대비, Text-Attributed Graph 벤치마크) | 지식 그래프 기반 추론 에이전트, 소셜 네트워크 분석, 코드 의존성 그래프 탐색 등 구조화 데이터를 다루는 에이전트에 RL 기반 탐색 전략으로 직접 적용 가능. | **상** — 구체적인 수치(17.5-28.4%p 개선)와 함께 그래프 구조 환경에서의 Agentic AI 신규 패러다임을 제시한 실증 연구. |
| [The Evolution of Tool Use in LLM Agents: From Single-Tool Call to Multi-Tool Orchestration](https://arxiv.org/abs/2603.22862) | 단일 도구 호출에서 장기 멀티 툴 오케스트레이션으로의 패러다임 전환을 6차원(계획·학습·안전·효율·역량·벤치마크) 통합 프레임워크로 체계화. 분산된 연구를 하나의 지도로 정리. | 기존 문헌을 inference-time planning / training / safety / efficiency / capability / benchmark 6차원으로 분류 분석. 소프트웨어 엔지니어링·엔터프라이즈·GUI·모바일 환경 적용 사례 포함. | N/A (서베이 논문) | 복잡한 다단계 워크플로우 에이전트 설계 시 도구 통합 전략(prompt-based vs. SFT vs. RL) 선택 로드맵으로 활용. safety·efficiency 트레이드오프 분석에 특히 유용. | **중** — 멀티 툴 오케스트레이션 분야의 최신 연구 지형을 6차원으로 정리한 포괄적 서베이로 실무자·연구자 모두에게 필수 참조 문서. |
| [Agentic Reasoning for Large Language Models](https://arxiv.org/abs/2601.12538) | Agentic Reasoning을 foundational(단일 에이전트) / self-evolving(피드백 기반 자기진화) / collective(멀티에이전트 협업) 3계층으로 구분하고 in-context vs. post-training 추론을 통합 프레임워크로 체계화. | 29명 공저 대규모 서베이. RL·SFT 최적화 전략, 환경 동역학 3계층 분류, 실세계 응용(과학·로봇·의료·수학) 포함. | N/A (서베이 논문) | 에이전트 시스템의 자기진화(self-refinement) 및 멀티에이전트 협업 설계 시 추론 방식 채택 기준 제공. RL vs. SFT 선택 근거 문서로 활용. | **중** — 29명 공동 집필 포괄적 서베이로 Agentic AI 추론 분야의 3계층 분류 체계를 처음 체계화한 기준 문서. |

## 실행 로그
- Transcript 폴백: 없음
