# Glama TDQS C등급(2.9/5.0) 분석 및 개선 검토

- 작성일: 2026-12-06
- 대상: Glama 점수 페이지 `https://glama.ai/mcp/servers/call518/MCP-OpenStack-Ops/score`
  (2026-12-04 채점, 72개 도구)
- 분석 기준: `main` @ `89db4c4` (작업 트리 clean)
- 범위: 2~9절은 `89db4c4` 시점의 분석입니다. 그 뒤의 조치는 0절에 있습니다.

## 0. 진행 상태 (2026-12-06 갱신)

2~9절의 "없음", "결함" 같은 현황 서술은 `89db4c4` 기준입니다. 이후 아래와 같이
반영했습니다.

| 항목 | 상태 | 커밋 |
|---|---|---|
| 결함: `get_instance` 설명의 "Consolidates" 주장 (4.2절) | 수정. 현재 프로젝트만 조회한다는 점과 `all_projects=true`로 쓸 도구를 명시. 수정 전 설명에서 실패하는 테스트 추가 | `9b549e6` |
| 권장 1·2: C등급 14개, B등급 12개 설명 보강 (5절) | 반영. 29개 도구(C 14, B 12, LB `list`/`details`/`status` 3) 설명에 사용 조건과 형제 도구 추가 | `2f10f7b` |
| 권장 3: 읽기 도구 `readOnlyHint` (6절) | 반영. `get_*`/`search_*` 72개 모두에 적용, `set_*`에는 없음. 등록 테스트가 수정 기능을 끈 상태와 켠 상태 모두에서 검사 | `2f10f7b` |
| 권장 4: 인스턴스·LB 도구 군 경계 (4.2절) | 반영 (설명만 수정, 도구 제거 없음) | `9b549e6`, `2f10f7b` |
| 권장 5: `set_alarms` / `set_load_balancer_listener` 언급 (4.3절) | 반영. `ALLOW_MODIFY_OPERATIONS=true`일 때만 존재한다고 명시 | `2f10f7b` |
| 선택 6·7: 도구 제거·통합 (7절) | 진행하지 않음 | - |

**검증:** 로컬 단위 테스트 1460/1460 (100%). 결과는 `docs/validation.md`에
기록했습니다. live 점검과 **Glama TDQS 재채점은 하지 않았으므로 점수 개선은
확인되지 않았습니다.**

**작업 중 발견한 기존 결함 (미수정, 동작 변경이 필요해 범위 밖):**

1. `get_load_balancer_quotas`: Octavia가 필드를 빠뜨려도 `-1`을 넣습니다. `-1`은
   Octavia의 "무제한" 값이라 두 경우를 구분할 수 없습니다
   (`services/load_balancer/management.py`). 도구 설명에는 이 동작을 명시했습니다.
2. `get_instance_by_name`: 조회 중 예외가 나면 `None`을 반환해 "not found"로
   보고합니다. 실패가 "없음"으로 바뀝니다(`services/compute.py`의
   `get_instance_by_name`).
3. (가설, 미확인) `get_load_balancer_quotas`는 `project_id` 없이 호출하면
   `ALLOW_CROSS_PROJECT_READ`와 상관없이 Octavia가 돌려주는 모든 프로젝트의
   쿼터를 반환합니다. 현재 프로젝트 범위 규칙에 어긋나는지는 클라우드 정책에
   달려 있어 확인하지 못했습니다.

설명 불일치 1건은 함께 고쳤습니다. `get_hypervisor_details`의 인자 설명이
"Name/ID"였지만 실제로는 이름만 비교하므로 "name"으로 바꿨습니다(`2f10f7b`).

## 1. 요약

- **결론:** 점수를 가장 많이 깎는 요인은 Tool Count(2/5)가 아니라 **가장 약한
  도구 설명들(C등급 14개)** 입니다. 서버 점수 공식이 설명 품질에 70%를 두고, 그
  안에서 최저 도구 점수에 40%를 두기 때문입니다.
- **Tool Count는 1점 올라도 전체 점수가 0.075 오르는 데 그칩니다.** 그 1점을
  얻으려면 TDQS 기준으로 읽기 도구를 72개에서 25개 이하로 줄여야 합니다. 이는
  도구 이름을 깨는 대규모 호환성 변경이므로 비용 대비 효과가 가장 낮습니다.
- **권장 순서:** ① C/B등급 도구 설명 보강 → ② `ToolAnnotations` 추가 →
  ③ 인스턴스 도구 군의 경계 명확화(설명 우선) → ④ `set_*` 참조 문구 정리.
  ①~③만 해도 B(≥3.0)는 현실적이고, A(≥3.5)를 노려볼 수 있는 구조입니다.
  아래 예상치는 공식에서 역산한 추정이며, 실제 점수는 LLM 채점이라 달라질 수
  있습니다.

## 2. TDQS 채점 방식 (확인된 사실)

출처: [glama-ai/tool-definition-quality-score](https://github.com/glama-ai/tool-definition-quality-score),
[Glama TDQS 블로그](https://glama.ai/blog/2026-04-03-tool-definition-quality-score-tdqs)

**도구별 TDQS (1~5, 가중합)**

| 차원 | 가중치 | 5점 기준(요지) |
|---|---|---|
| Purpose Clarity | 25% | 구체적 동사+리소스, 형제 도구와 구분됨 |
| Usage Guidelines | 20% | 언제 쓰고 언제 쓰지 않는지, 대안 도구 이름 명시 |
| Behavioral Transparency | 20% | annotation이 못 담는 동작(파괴성, 권한, 제한) 공개. annotation이 없으면 설명이 전부 부담 |
| Parameter Semantics | 15% | 스키마 이상의 의미. 파라미터 0개면 기본 4 |
| Conciseness & Structure | 10% | 앞쪽에 핵심, 군더더기 없음 |
| Contextual Completeness | 10% | 복잡도 대비 완결성, output schema 필드 고려 |

**서버 단위 Coherence (1~5, 균등 평균)**: Disambiguation, Naming Consistency,
Tool Count Appropriateness, Completeness.

Tool Count 기준: 5점 = 대체로 3–15개, 3점 = 16–25개는 무거움, 2점 = 26개 이상,
1점 = 50개 이상. 72개인 이 서버는 기준상 1점 구간인데 2점을 받았습니다(LLM
채점이라 엄격한 구간 적용은 아님).

**공식**

- 설명 품질(DQ) = 0.6 × mean(TDQS) + 0.4 × **min(TDQS)**
- Coherence = 4개 차원 평균
- 전체 = 0.7 × DQ + 0.3 × Coherence
- 등급: A ≥ 3.5, B ≥ 3.0, C ≥ 2.0

## 3. 현재 점수 역산

- Coherence = (3 + 4 + 2 + 3) / 4 = **3.0**
- 전체 2.9 = 0.7 × DQ + 0.9 → DQ ≈ **2.8~2.9**
- C등급 도구가 있으므로 min(TDQS)는 2.0~2.9 구간이고, mean은 약 3.4~3.5로
  추정됩니다.

**레버리지 비교 (추정)**

| 변경 | 전체 점수 변화 |
|---|---|
| Coherence 차원 하나 +1점 (예: Tool Count 2→3) | +0.075 |
| min(TDQS) +1.0 (C 도구 전부를 B 이상으로) | +0.28 |
| mean(TDQS) +0.3 | +0.13 |

→ **최저점 도구를 끌어올리는 것이 Tool Count 개선보다 약 4배 효과적입니다.**

등급 도달 예시(추정): DQ 2.9 + Coherence 3.3 → 3.02(B).
DQ 3.5 + Coherence 3.5 → 3.5(A). 예를 들어 mean 3.7, min 3.2면 DQ 3.5입니다.

## 4. 차원별 분석

### 4.1 Tool Count 2/5

**Glama 근거:** 72개는 무겁고, 중복(인스턴스 도구 4개 중첩, LB list/details
중첩) 때문에 부풀려졌으며, 읽기 전용 서버는 절반 정도로 같은 범위를 다룰 수
있다는 판단입니다.

**저장소 사실**

- 도구 파일 128개 = `get_*` 71 + `search_*` 1 + `set_*` 56
- `set_*`는 `conditional_tool` 이 `ALLOW_MODIFY_OPERATIONS=true` 일 때만 등록합니다
  ([mcp_main.py:317](../../src/mcp_openstack_ops/mcp_main.py#L317)). Glama는 기본값(읽기
  전용)으로 스캔했기 때문에 72개만 채점됐습니다.
- **주의:** Glama 스캔 환경에서 수정 기능을 켜면 128개가 되어 Tool Count가 1점으로
  떨어질 가능성이 큽니다. 스캔 설정에서 `ALLOW_MODIFY_OPERATIONS`를 켜지 않아야
  합니다.

**선택지와 득실**

| 선택지 | 좋아지는 점 | 나빠지는 점 |
|---|---|---|
| A. 중복 도구 제거 (인스턴스 5→1~2, 아래 4.2) | Disambiguation 3→4 가능성, Tool Count 근거 문구 해소 | 72→69개 수준이라 Tool Count 구간은 그대로일 가능성 큼. 도구 이름을 쓰는 사용자 프롬프트/설정이 깨짐(호환성 변경), tests·docs·README 매핑 수정 필요 |
| B. 서비스별 통합 도구 (예: `get_load_balancer(resource=...)` 하나로 LB 15개 흡수) | 25개 이하로 줄이면 Tool Count 3 이상 | 대규모 breaking change. 파라미터가 늘어나 Parameter Semantics/Purpose Clarity 등 도구별 점수가 오히려 떨어질 수 있음. 검증 기록(`docs/validation.md`) 전면 재검증 필요 |
| C. Toolset 선택 (FastMCP 4.2.6의 `tags` + `enable`/`disable`로 env에서 서비스 그룹 선택) | 사용자가 필요한 서비스만 노출해 컨텍스트 절약 | 기본값을 축소해야 Glama 점수에 반영되는데, 그러면 기존 사용자의 기본 동작이 바뀜(회귀). 기본값을 유지하면 점수 변화 없음 |
| D. 유지 | 호환성 유지 | Tool Count 2 유지 (전체 영향 −0.075 수준) |

**권장:** 지금은 D(유지) + 4.2의 설명 정리입니다. 점수만을 위해 B를 하는 것은
권하지 않습니다. C는 컨텍스트 절약이라는 별도 가치가 있을 때 검토할 만하지만,
기본값을 유지하면 점수에는 반영되지 않습니다.

### 4.2 Disambiguation 3/5

**Glama 근거:** 인스턴스 군(`get_instance`, `get_instance_details`,
`get_instance_by_name`, `get_instances_by_status`, `search_instances`)이 공존하는데,
`get_instance`는 나머지 넷을 "통합한다"고 스스로 설명합니다.

**저장소 사실**

| 도구 | names/ids | status | 검색 | `all_projects` | 페이지 |
|---|---|---|---|---|---|
| `get_instance` | ✅ | ✅ | ✅ | **❌** | ✅ |
| `get_instance_details` | ✅ | ❌ | ❌ | ✅ | ✅ |
| `get_instance_by_name` | 1개 | ❌ | ❌ | ❌ | ❌ |
| `get_instances_by_status` | ❌ | ✅ (값 검증 + ToolError) | ❌ | ✅ | ✅ |
| `search_instances` | ❌ | ❌ | ✅ | ✅ | ✅ |

- **결함(설명과 동작 불일치):**
  [get_instance.py](../../src/mcp_openstack_ops/tools/get_instance.py)의 docstring은
  "Consolidates functionality from get_instance_details, get_instance_by_name,
  get_instances_by_status, and search_instances"라고 하지만, `all_projects`를
  지원하지 않습니다. `all_projects`를 지원하는 형제 도구 3개를 실제로는 대체할 수
  없으므로 설명이 틀렸습니다. 수정이 필요합니다.
- 확인했지만 결함이 아닌 항목: `get_instance(ids=...)`의 "Use IDs as names for now"
  주석은 우려와 달리 동작합니다. `services/compute.py`의 필터가 `server.id`도
  비교합니다([compute.py:209-213](../../src/mcp_openstack_ops/services/compute.py#L209-L213)).
- `get_instance_by_name`은 `get_instance(names=...)`로 완전히 대체됩니다(페이지와
  `all_projects`도 없음). 다섯 중 가장 존재 이유가 약합니다.
- LB 군: `get_load_balancer_list` / `get_load_balancer_details` /
  `get_load_balancer_status` 의 경계도 Glama가 중첩으로 지적했습니다.

**권장 (호환성 유지 순)**

1. **설명만 수정 (비파괴):** `get_instance`의 "Consolidates" 문구를 사실대로
   고칩니다. 형제 도구마다 "이 도구는 X일 때 사용, Y는 `get_instance`/…"처럼
   서로의 이름과 사용 조건을 명시합니다. LB 3종도 같은 방식으로 정리합니다.
2. **선택적 제거(호환성 변경, 승인 필요):** `get_instance_by_name`을 제거합니다.
   tests 3개, docs 4개, src 9개 파일이 참조합니다. 나머지 도구 제거는 먼저
   `get_instance`에 `all_projects`를 추가해야 기능 손실이 없습니다.

### 4.3 Completeness 3/5

**Glama 근거:** 서버가 엄격한 읽기 전용이고, 설명에서 언급한 `set_alarms`,
`set_load_balancer_listener`가 도구 목록에 없습니다.

**저장소 사실:** 읽기 도구 docstring에서 `set_*`를 언급하는 곳은 정확히 2개입니다.

- [get_gnocchi_service_info.py](../../src/mcp_openstack_ops/tools/get_gnocchi_service_info.py) → `set_alarms`
- [get_secrets.py](../../src/mcp_openstack_ops/tools/get_secrets.py) → `set_load_balancer_listener`

**권장:** 두 언급에 "`ALLOW_MODIFY_OPERATIONS=true`일 때만 등록됨"을 붙입니다.
읽기 전용이라는 점은 의도된 설계이므로 바꾸지 않습니다. 대신 설명에서 "수정은
`set_*`, 기본 비활성"이라고 밝히면, 채점 모델이 기능 공백이 아니라 의도된
제한으로 볼 여지가 생깁니다. 점수가 오른다는 보장은 없습니다.

### 4.4 Naming Consistency 4/5

**Glama 근거:** `get_*` + 서비스 접두사로 일관되지만, `get_volume_list`와
`get_instance` / `get_instance_by_name` 같은 예외가 있습니다.

- 이름 불일치 예: `get_volume_list`, `get_keypair_list`, `get_user_list`,
  `get_load_balancer_list`, `get_image_detail_list` 는 `_list` 접미사를 쓰고, 다른
  목록 도구는 복수형(`get_subnets`, `get_routers`)을 씁니다. `search_instances`만
  동사가 다릅니다.
- 이름 변경은 breaking change라서, 이 차원을 위해 이름을 바꾸는 것은 권하지
  않습니다(+1점 = 전체 +0.075).

## 5. 도구별 설명 품질 (가장 큰 레버)

Glama 도구별 등급: **A 46 / B 12 / C 14**. 등급과 docstring 특성을 저장소에서
측정했습니다(AST로 docstring 추출).

| 등급 | 도구 수 | docstring 길이 중앙값 | "Use when…" 사용 지침 포함 | 다른 `get_*` 도구 언급 |
|---|---|---|---|---|
| A | 46 | 808자 | 54% | 24% |
| B | 12 | 988자 | 42% | 0% |
| C | 14 | 466자 | **7%** | **0%** |

**관찰:** C등급은 짧고, 사용 지침과 형제 도구 언급이 거의 없습니다. B등급은 길어도
형제 도구 언급이 0%입니다. 이는 TDQS의 Purpose Clarity 5점("형제와 구분")과 Usage
Guidelines 5점("대안 도구 명시") 기준과 일치합니다.

**C등급 14개 (docstring 길이순)**

| 도구 | 길이 | 비고 |
|---|---|---|
| `get_server_volumes` | 163자 | 한 줄 설명. 반환 필드 설명 없음 |
| `get_image_members` | 346 | |
| `get_load_balancer_flavors` | 361 | |
| `get_load_balancer_providers` | 365 | |
| `get_availability_zones` | 380 | |
| `get_load_balancer_availability_zones` | 383 | `get_availability_zones`(Nova/Cinder)와 구분 필요 |
| `get_hypervisor_details` | 466 | capacity ≠ 사용량이라는 설명이 있으면 유리 |
| `get_load_balancer_quotas` | 466 | `get_quota`와 구분 필요 |
| `get_load_balancer_l7_rules` | 474 | `l7_policies`와의 관계 |
| `get_load_balancer_l7_policies` | 538 | |
| `get_server_groups` | 720 | |
| `get_project_details` | 870 | |
| `get_service_status` | 1158 | `get_services`, `get_compute_agents`, `get_network_agents`와 구분 필요 |
| `get_instances_by_status` | 1200 | 길지만 `get_instance(status=…)`와의 관계 설명 없음 |

**B등급 12개:** `get_domains`, `get_floating_ips`, `get_heat_stack_details`,
`get_identity_groups`, `get_instance_by_name`, `get_instance_details`,
`get_load_balancer_amphorae`, `get_security_groups`, `get_server_migrations`,
`get_volume_list`, `get_volume_snapshots`, `search_instances`

**권장 템플릿 (C/B 26개에 적용)**

```text
<한 줄: 동사 + OpenStack 리소스 + 범위(현재 프로젝트)>.
Use when <조건>. For <다른 경우>, use <sibling_tool> instead.
<동작: 읽기 전용, 필요한 서비스(예: Octavia), 정책상 admin 필요 여부, 페이지 동작>.
Args: <스키마에 없는 의미: 허용값, 이름/ID 허용 여부>
Returns: <주요 필드 이름>, 서비스 부재/권한 거부 시의 오류 형태.
```

설명을 고칠 때는 프로젝트 규칙도 함께 지켜야 합니다. 도구별 동작은 docstring에
두고, 여러 도구에 걸친 규칙만 `server_instructions.md`에 둡니다.

## 6. Annotations (도구별 Behavioral Transparency 20%)

- **사실:** `src/`에 `annotations` / `readOnlyHint` / `ToolAnnotations` 사용이
  없습니다. 128개 도구 모두 `-> str`로 반환하며 output schema가 없습니다.
- **사실:** 설치된 FastMCP 4.2.6의 `FastMCP.tool()`은 `annotations`, `title`,
  `tags`, `output_schema` 인자를 지원합니다(`inspect.signature`로 확인).
- TDQS 기준상 annotation이 없으면 설명이 행동 공개를 전부 떠맡습니다.

**권장:** `get_*`/`search_*`에 `readOnlyHint=True`, `openWorldHint=True`를 붙이고,
`set_*`에는 action에 따라 `destructiveHint`를 붙입니다. `set_*`는 한 도구가
create/delete를 함께 하므로 보수적으로 `destructiveHint=True`가 맞습니다.
읽기 도구 72개는 일괄 적용이 쉽고 동작 변경이 없습니다. 영향은 클라이언트가
annotation을 해석하는 방식에만 생깁니다. 예를 들어 일부 클라이언트는
readOnly 도구의 확인 프롬프트를 생략할 수 있습니다.

## 7. 권장 실행 계획

| 순서 | 작업 | 호환성 | 예상 효과(추정) | 확인 방법 |
|---|---|---|---|---|
| 1 | C등급 14개 docstring을 템플릿으로 보강 | 유지 | min ↑ → 전체 +0.2~0.3 | unit tests, 로컬 TDQS CLI(`npx mcp-tdqs score …`) 또는 Glama 재채점 |
| 2 | B등급 12개에 형제 도구 언급과 사용 조건 추가 | 유지 | mean ↑ | 동일 |
| 3 | 읽기 도구 72개에 `ToolAnnotations(readOnlyHint=True)` | 유지 | Behavioral Transparency ↑ | MCP `tools/list` 출력 확인, unit tests |
| 4 | `get_instance` "Consolidates" 문구 수정, 인스턴스/LB 군 경계 명시 | 유지 | Disambiguation 3→4 가능 | 동일 |
| 5 | `set_alarms` / `set_load_balancer_listener` 언급에 조건 문구 추가 | 유지 | Completeness 근거 해소 | 동일 |
| 6 | (선택, 승인 필요) `get_instance_by_name` 제거 | **변경** | Disambiguation 보강 | tests/docs/README 매핑 갱신 |
| 7 | (보류) 서비스별 통합으로 25개 이하 | **대규모 변경** | Tool Count 3 | 권하지 않음 |

1~5만으로 예상되는 결과(추정): Coherence 3.0→3.25, DQ 2.9→3.3~3.5,
전체 3.3~3.4(B)입니다. A를 받으려면 C/B 도구를 대부분 A로 올려야 합니다.

**참고:** `npx mcp-tdqs`는 외부 패키지이고, 채점에 LLM API를 호출할 수 있습니다.
실행 전에 설치와 키 사용에 대한 별도 확인이 필요합니다.

## 8. 진행 시 프로젝트 규칙상 필요한 동반 작업

- docstring 변경으로 도구의 동작, 파라미터, 이름이 바뀌면 README.md/README.ko.md의
  **OpenStack CLI vs MCP Tools Mapping**과 `docs/validation.md`/`.ko.md`를 함께
  갱신해야 합니다. 설명만 바꾸면 매핑 행 변경은 필요 없을 수 있습니다.
- 도구를 제거하거나 이름을 바꾸면 `server_instructions.md`와 docs 가이드 전체에서
  참조를 정리해야 합니다.
- 실행 후 unit test 결과를 `docs/validation.md`에 기록해야 합니다.

## 9. 확인하지 못한 것 / 한계

- Glama 페이지는 도구별 **숫자 점수와 비평 문구를 제공하지 않습니다**(등급만).
  min/mean은 공식에서 역산한 추정입니다.
- TDQS는 LLM 채점이라 같은 설명이라도 재채점 시 변동이 있을 수 있습니다.
- 로컬 TDQS CLI는 실행하지 않았습니다(외부 패키지 설치 및 LLM 호출 필요).
- Glama가 어떤 환경 변수로 서버를 스캔하는지는 확인하지 못했습니다. 72개라는
  수치로 보아 `ALLOW_MODIFY_OPERATIONS` 기본값(false)으로 추정합니다.
