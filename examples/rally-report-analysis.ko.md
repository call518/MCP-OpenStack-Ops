[English](rally-report-analysis.md) | **Korean**

# 샘플: Claude Desktop에서 작성한 Rally 리포트 분석

Rally 리포트 도구 `get_rally_report_list`와 `get_rally_report_analysis`로 MCP
클라이언트가 작성할 수 있는 결과의 예시입니다. 어떤 결과를 기대할 수 있는지 참고하는
용도이며, 이 프로젝트의 검증 근거는 아닙니다.

**만든 방법**

- 클라이언트: `.mcpb` 확장 번들을 설치하고 **Rally report directory**를 지정한
  Claude Desktop(Windows)([Rally 리포트 분석](../docs/configuration.ko.md#rally-리포트-분석)).
- 리포트: 단일 노드 Kolla-Ansible 랩 클라우드의 Rally 5.2.0 task 리포트 1개,
  2026-12-06.
- 요청:

  ```text
  가장 최근 Rally 리포트를 상세히 분석해서 Markdown 형식의 정식 보고서로 작성해줘.
  ```

**어떤 내용이 어디서 왔는지**

- 도구가 제공한 것은 리포트 데이터입니다. 서비스별·workload별 결과, 소요 시간,
  atomic action, 반복 횟수, 오류가 없다는 사실이 여기에 해당합니다.
- 나머지는 모델이 작성했습니다. 보고서 구성, hard reboot 폴백 추정 같은 해석, 로그
  확인 방법, 권고 사항, 외부 참고 자료(Nova 설정 문서, Launchpad 버그)가 여기에
  해당합니다. 도구는 이 내용을 만들거나 확인하지 않으며, 이 프로젝트에서도 검증하지
  않았습니다.
- 모델, 요청, 리포트가 다르면 결과도 달라집니다.

아래는 받은 보고서를 수정 없이 옮긴 것입니다.

---

# Rally 성능·기능 검증 결과 분석 보고서

| 항목 | 내용 |
|---|---|
| 대상 리포트 | `kolla-single-full-2026-12-06T17-36-44UTC` (JSON 기준 분석) |
| Task UUID | `80674624-586f-4a43-8753-73a63641cd3e` |
| 대상 환경 | OpenStack-Kolla-Single (단일 노드, Kolla-Ansible) |
| 수행 시간 | 2026-12-06 17:36:46 ~ 18:20:59 UTC (약 44분 13초) |
| 도구 버전 | Rally 5.2.0 (report format 1.2) |
| 작성일 | 2026-12-07 |

---

## 1. 요약 (Executive Summary)

- **전체 결과: 정상.** 워크로드 144개 전부 SLA 통과, 반복(iteration) 2,004회 중 실패 0건, Context setup/cleanup 오류 0건.
- 검증 범위: Keystone, Nova, Cinder, Neutron, Glance, Heat, Octavia, Barbican, Gnocchi, Placement 및 VM 내부 실행(VMTasks)까지 31개 시나리오 그룹.
- 동시성 미달(요청 concurrency 미도달) 및 고분산(max/median ≥ 2.0) 워크로드 없음.
- **확인 필요 이상 징후 1건**: `NovaServers.boot_and_bounce_server`의 `nova.soft_reboot_server`가 **123.189초** 소요. 동일 반복 내 hard reboot는 2.275초. Nova libvirt 기본 soft reboot 대기시간(120초) 만료 후 hard reboot로 전환된 패턴과 수치가 일치함 (6장 참조, 로그 확인 전까지 추정).
- 관찰 사항 3건(성능 저하 아님, 참고 수준): Octavia LB 프로비저닝 39~45초, Keystone 토큰 검증 시나리오의 미계측 구간 약 1.2초, Gnocchi 조회 API의 동시성 민감도.

---

## 2. 검증 범위 및 서비스별 결과

| 서비스 | 워크로드 | 실패 워크로드 | 반복 | 실패 반복 |
|---|---|---|---|---|
| Authenticate | 7 | 0 | 112 | 0 |
| KeystoneBasic | 12 | 0 | 122 | 0 |
| NovaServers | 15 | 0 | 151 | 0 |
| Nova 기타 (Aggregates/AZ/Flavors/Hypervisors/Keypair/ServerGroups/Services) | 13 | 0 | 26 | 0 |
| CinderVolumes / VolumeTypes / Qos / VolumeBackups | 24 | 0 | 76 | 0 |
| NeutronNetworks / SecurityGroup | 13 | 0 | 98 | 0 |
| GlanceImages | 7 | 0 | 125 | 0 |
| HeatStacks | 15 | 0 | 45 | 0 |
| Octavia | 3 | 0 | 4 | 0 |
| Barbican (Secrets/Containers/Orders) | 9 | 0 | 116 | 0 |
| Gnocchi (전체) | 7 | 0 | 112 | 0 |
| Quotas | 7 | 0 | 14 | 0 |
| ReadOnlyAPI (10개 서비스) | 10 | 0 | 1,000 | 0 |
| VMTasks | 2 | 0 | 4 | 0 |
| **합계** | **144** | **0** | **2,004** | **0** |

- 부하 구간 합계(load duration): 1,600.2초 / 전체 구간 합계(full duration): 2,429.9초
- 차이 829.7초(약 34%)는 Context setup/cleanup(사용자·네트워크 생성/삭제 등) 소요분.

**SLA 기준 관련 유의사항:** 상세 조회한 워크로드 3건의 SLA 기준은 `failure_rate` (0%)만 설정되어 있음. 즉 본 리포트의 "SLA pass"는 **기능 성공 여부**를 의미하며, 응답시간 기준(`max_seconds_per_iteration`, `max_avg_duration` 등) 충족 여부는 판정 대상이 아님.

---

## 3. 기능 검증 결과 ([F] 워크로드)

모든 기능 시나리오 성공. 주요 수명주기 검증 항목은 다음과 같다.

| 영역 | 검증 항목 | 결과 |
|---|---|---|
| Nova | 서버 수명주기(stop/start, soft/hard reboot, pause, suspend, lock, rescue, shelve), rebuild, snapshot, 콘솔 출력/URL, Floating IP, 인터페이스 hot-plug, 볼륨 attach/extend, 볼륨 스냅샷 부팅 | 성공 |
| Cinder | extend/update/clone/transfer, 백업·복원(cinder-backup), 증분 백업, 이미지 업로드, 중첩 스냅샷, 암호화 볼륨 타입, QoS | 성공 |
| Neutron | network/subnet/port/router CRUD, 보안그룹, Floating IP associate/dissociate, 포트 바인딩 | 성공 |
| Glance | 업로드/다운로드/비활성화, interoperable import(glance-direct), 이미지 기반 부팅 | 성공 |
| Heat | 스택 CRUD, check/suspend/resume, snapshot/restore, outputs, AutoScaling(웹훅 scale up/down), 네트워크+서버+볼륨 스택 | 성공 |
| Octavia | Amphora LB 생성/통계/업데이트/삭제 | 성공 |
| Barbican / Gnocchi / Quotas | Secret·Container·Order, Archive policy/Resource/Metric, Nova·Cinder·Neutron 쿼터 | 성공 |
| VMTasks | 부팅 → Floating IP → SSH → metadata 확인 → 삭제, 게스트 내 dd 부하 | 성공 |

VMTasks 성공은 메타데이터 서비스, L3/Floating IP 경로, 보안그룹, SSH 접근까지 데이터 플레인 전체가 정상 동작함을 의미한다.

---

## 4. 성능 분석 ([P] 워크로드)

### 4.1 인스턴스/볼륨 프로비저닝

| 워크로드 | 반복×동시성 | Median(s) | 95%ile(s) | Max(s) |
|---|---|---|---|---|
| NovaServers.boot_and_delete_server (이미지 부팅) | 20×4 | 9.417 | 14.200 | 14.510 |
| NovaServers.boot_server_from_volume_and_delete (볼륨 부팅) | 15×4 | 15.776 | 20.330 | 20.331 |
| NovaServers.boot_and_delete_multiple_servers (multi_boot) | 5×1 | 14.133 | 19.428 | 20.251 |
| CinderVolumes.create_and_delete_volume (빈 볼륨) | 20×4 | 4.652 | 4.720 | 4.795 |
| CinderVolumes.create_and_delete_volume (이미지→볼륨) | 20×4 | 6.777 | 6.912 | 6.968 |
| GlanceImages.create_and_delete_image | 20×4 | 3.911 | 5.516 | 5.693 |
| HeatStacks.create_and_delete_stack (리소스 없음) | 20×4 | 4.829 | 5.400 | 5.981 |

- 단일 부팅(boot_and_bounce 내 `nova.boot_server`) 6.394초 + 삭제 2.182초 ≈ 8.6초 대비, 동시성 4 환경의 이미지 부팅 median 9.417초로 **동시성에 따른 지연 증가는 경미**.
- 볼륨 부팅은 이미지 부팅 대비 median 약 +6.4초. `nova.boot_server`가 iteration의 53%(8.57초)를 차지하며, 이미지→볼륨 변환 비용이 포함된 결과로 판단.
- Cinder 볼륨 생성은 편차가 매우 작음(median-max 차 0.2초 미만) — LVM thin 백엔드 안정적.

### 4.2 네트워크

| 워크로드 | 반복×동시성 | Median(s) | 95%ile(s) |
|---|---|---|---|
| create_and_delete_networks | 20×4 | 0.612 | 0.651 |
| create_and_delete_ports | 20×4 | 2.956 | 3.346 |
| create_and_delete_routers | 20×2 | 3.704 | 4.566 |
| create_and_delete_floating_ips | 20×4 | 1.331 | 1.524 |

라우터 생성/삭제가 상대적으로 무겁지만(L3 agent namespace 처리 포함) 편차 범위 정상.

### 4.3 인증 및 Read-only API 부하 (100회 × 동시성 10)

| 워크로드 | Median(s) | 95%ile(s) | Max(s) |
|---|---|---|---|
| Authenticate.keystone (토큰 발급) | 0.593 | 0.801 | 0.931 |
| KeystoneBasic.authenticate_user_and_validate_token | 2.390 | 2.795 | 3.058 |
| ReadOnlyAPI.gnocchi | 2.803 | 3.686 | 4.671 |
| ReadOnlyAPI.neutron | 2.388 | 3.072 | 3.447 |
| ReadOnlyAPI.nova | 1.653 | 1.973 | 2.047 |
| NovaServers.list_servers | 0.956 | 1.457 | 1.698 |
| ReadOnlyAPI.keystone | 1.188 | 1.505 | 1.690 |
| GlanceImages.list_images | 1.177 | 1.384 | 1.529 |
| ReadOnlyAPI.heat | 1.008 | 1.463 | 1.533 |
| ReadOnlyAPI.cinder | 0.973 | 1.236 | 1.343 |
| ReadOnlyAPI.placement | 0.887 | 1.171 | 1.414 |
| ReadOnlyAPI.glance | 0.788 | 1.015 | 1.132 |
| ReadOnlyAPI.octavia | 0.773 | 1.033 | 1.172 |
| ReadOnlyAPI.barbican | 0.681 | 1.005 | 1.093 |
| BarbicanSecrets.create_and_delete | 0.624 | 0.786 | 0.912 |
| GnocchiMetric.create_delete_metric | 0.585 | 0.723 | 1.024 |

※ ReadOnlyAPI 값은 서비스별로 호출하는 API 개수가 달라 서비스 간 절대 비교 지표가 아님. 동일 시나리오의 차기 실행 대비 추세 비교용으로 사용.

---

## 5. 지연 상위 항목 (Atomic action 기준)

| 워크로드 | Action | 95%ile(s) | Iteration 대비 비중 |
|---|---|---|---|
| NovaServers.boot_and_bounce_server | nova.soft_reboot_server | 123.189 | 62% |
| Octavia.create_and_delete_loadbalancers | octavia.wait_for_loadbalancers | 44.851 | 96% |
| Octavia.create_and_update_loadbalancers | octavia.wait_for_loadbalancers | 38.882 | 96% |
| Octavia.create_and_stats_loadbalancers | octavia.wait_for_loadbalancers | 38.786 | 96% |
| NovaServers.boot_and_bounce_server | nova.shelve_and_unshelve_server | 23.740 | 12% |
| NovaServers.boot_and_bounce_server | nova.stop_and_start_server | 17.913 | 9% |
| NovaServers.boot_and_rebuild_server | nova.rebuild_server | 17.153 | 65% |
| NovaServers.boot_and_delete_multiple_servers | nova.boot_servers | 15.351 | – |
| NovaServers.boot_and_bounce_server | nova.rescue_and_unrescue_server | 15.321 | 8% |
| CinderVolumeBackups.create_incremental_volume_backup | cinder_v3.create_backup (×2) | 14.407 | 62% |

---

## 6. 주요 이상 징후 상세

### 6.1 [확인 필요] Soft reboot 123초 소요 — hard reboot 폴백 추정

**사실 (리포트 데이터)**

| Action | 소요(s) |
|---|---|
| nova.boot_server | 6.394 |
| nova.stop_and_start_server | 17.913 |
| **nova.soft_reboot_server** | **123.189** |
| nova.reboot_server (hard) | 2.275 |
| nova.pause_and_unpause_server | 4.471 |
| nova.suspend_and_resume_server | 4.362 |
| nova.rescue_and_unrescue_server | 15.321 |
| nova.shelve_and_unshelve_server | 23.740 |
| 전체 iteration | 199.995 |

- 이미지: `cirros-0.6.3-x86_64`, Flavor: `m1.tiny`, 반복 1회 / 동시성 1.
- 워크로드 시작 2026-12-06T17:40:19 UTC. soft reboot 구간은 대략 17:40:44 ~ 17:42:48 UTC (boot + stop/start 경과 후).

**판단 근거**

- Nova libvirt 드라이버는 soft reboot 요청 후 게스트가 종료되지 않으면 hard reboot로 전환하며, 대기시간 설정 `[libvirt] wait_soft_reboot_seconds`의 기본값은 120초이다.
- Nova의 soft reboot는 게스트 OS의 ACPI 처리에 의존하며, 게스트가 응답하지 않으면 기본 2분 대기 후 hard reboot가 수행된다는 점이 Tempest 관련 버그 트래커에도 기술되어 있다.
- 측정값 123.189초 ≈ 120초(대기) + hard reboot 소요(본 실행 기준 2.275초) + 약 0.9초로, 폴백 패턴과 수치상 일치.

**영향**

- 기능 실패 아님(SLA pass). 다만 시나리오 결과는 "soft reboot 성공"이 아니라 "최종적으로 ACTIVE 복귀"만을 보장함.
- 본 워크로드 단독으로 iteration 시간의 62%, 전체 Task 시간 중 약 2분을 점유.

**확인 방법 (원인 분기용 최소 확인)**

목적: soft reboot가 실제로 hard reboot로 폴백되었는지 nova-compute 로그로 확정.

```bash
grep -n "soft reboot" /var/log/kolla/nova/nova-compute.log | grep "2026-12-06 17:4"
```

| 결과 | 의미 |
|---|---|
| `Failed to soft reboot instance. Trying hard reboot.` 경고 존재 | 폴백 확정. 게스트(CirrOS)가 ACPI 종료 요청에 120초 내 반응하지 않은 것. 원인은 게스트 측 또는 대기시간 설정 측으로 좁혀짐 |
| 해당 경고 없음, 정상 soft reboot 로그만 존재 | 폴백 아님. 게스트 종료/재기동 자체가 느렸던 것으로, 원인 범위가 하이퍼바이저/게스트 부팅 지연으로 이동 |

※ 로그 타임스탬프가 로컬 타임존으로 기록된 경우 grep 시간 패턴 보정 필요. 결과 확인 전까지 해결 절차는 기술하지 않음.

### 6.2 [관찰] Octavia LB 프로비저닝 39~45초

- 3개 Octavia 워크로드 모두 `octavia.wait_for_loadbalancers`가 iteration의 96% 차지.
- Amphora 기반 LB는 서비스 VM(amphora) 부팅 후 ACTIVE로 전환되므로, 이 대기시간은 amphora 인스턴스 부팅 시간이 지배하는 구조. 오류·재시도 흔적 없음.
- 기준치(SLA) 미설정 상태이므로 현재 값을 베이스라인으로 기록할 것을 권고.

### 6.3 [관찰] Keystone 토큰 발급+검증 시나리오의 미계측 구간

| 구분 | Avg(s) |
|---|---|
| keystone_v3.fetch_token | 0.543 |
| keystone_v3.validate_token | 0.653 |
| 전체 iteration | 2.406 |
| **Atomic action 미포함 구간** | **약 1.21** |

- Atomic action 합(약 1.2초) 대비 iteration 전체가 약 2배. 차이 구간은 Rally가 atomic으로 계측하지 않는 처리(클라이언트/세션 생성 등)로 추정되나, 리포트 데이터만으로는 내역 확인 불가.
- 단순 토큰 발급(Authenticate.keystone) median 0.593초와 비교 시 Keystone 자체 응답 성능 이상으로 보기는 어려움. 실패 0건.

### 6.4 [관찰] Gnocchi 조회 API의 동시성 민감도

- `ReadOnlyAPI.gnocchi` median 2.803초로 ReadOnlyAPI 중 최대. `gnocchi.list_metrics`가 median 1.555초(iteration의 약 55%), `list_resources` 0.764초.
- 반복 #37~#40에서 4.4~4.7초로 일시 상승, 마지막 반복 #97~#100(동시 실행 수 감소 구간)은 1.5~1.9초로 하락 → 동시 요청 수에 따라 응답시간이 변동하는 패턴.
- 메트릭/리소스 수 증가 시 list 계열 응답시간이 함께 증가할 수 있으므로 차기 실행에서 추세 비교 권고.

---

## 7. 리포트 한계

- Rally는 cleanup 실패를 경고 로그로만 남기며 리포트에는 반영되지 않음. 잔존 리소스 여부는 본 리포트로 판단 불가.
- 이번 실행은 비교 대상(baseline) 리포트가 없어 추세·회귀 분석 미수행. 리포트 디렉터리에 존재하는 리포트는 본 건 1개뿐.
- 리포트에는 OpenStack/Kolla 버전 정보가 포함되어 있지 않음.

---

## 8. 결론 및 권고

**결론:** 단일 노드 환경에서 핵심 서비스 전 영역의 기능 검증이 실패 없이 통과했으며, 동시성 4~10 수준의 부하에서 오류·동시성 미달·고분산 현상은 확인되지 않았다. 운영상 즉시 조치가 필요한 장애 징후는 없다.

**권고 사항**

| 우선순위 | 항목 | 내용 |
|---|---|---|
| 1 | Soft reboot 폴백 여부 확인 | 6.1의 로그 확인 수행. 결과에 따라 후속 조치 결정 |
| 2 | 잔존 리소스 점검 | Rally 생성 리소스(이름 접두어 `s_rally_` 등) 잔존 여부를 서버·볼륨·네트워크·LB 대상으로 확인 |
| 3 | 베이스라인 등록 | 본 리포트를 baseline으로 지정하여 차기 실행 시 `baseline` 비교(신규 실패, 95%ile 변화) 수행 |
| 4 | 성능 SLA 추가 검토 | 현재 failure_rate만 판정 중. 주요 [P] 워크로드에 `max_avg_duration` 등 응답시간 기준을 추가하면 성능 회귀를 SLA로 자동 검출 가능 |

---

## 부록. 참고 자료

- Rally 리포트 원본: `kolla-single-full-2026-12-06T17-36-44UTC.json` / `.html`
- Nova `[libvirt] wait_soft_reboot_seconds` 기본값 120초 및 hard reboot 폴백 동작: OpenStack Compute 설정 문서(Grizzly 관리자 가이드 libvirt 옵션 표), openstack-manuals nova-libvirt 옵션 표
- Soft reboot의 게스트 ACPI 의존성 및 2분 대기 후 hard reboot: Launchpad Bug #1014647
